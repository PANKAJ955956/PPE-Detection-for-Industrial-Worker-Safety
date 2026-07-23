import os
import smtplib
import urllib.request
import json
import logging
import base64
import asyncio
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from backend.app.config.config import settings
from backend.app.models.alert import Alert
from backend.app.repositories.alert_repository import AlertRepository

logger = logging.getLogger("ppe_detection.alert_service")

class AlertService:
    """
    Handles multi-channel alert delivery (Email, SMS, WhatsApp, Slack, Telegram)
    for safety compliance violations. Integrates asynchronous background runners.
    """
    def __init__(self, db: Session):
        self.db = db
        self.alert_repo = AlertRepository(db)

    def dispatch_alert(self, violation_obj: Any, image_path: Optional[str] = None) -> None:
        """
        Main entrypoint. Schedules alert transmission across active channels
        using asynchronous execution loop tasks.
        """
        # Formulate description text for notifications
        missing_items = json.loads(violation_obj.missing_ppe)
        items_str = ", ".join(missing_items) if missing_items else "Multiple Items"
        
        msg_body = (
            f"🚨 SAFETY COMPLIANCE ALERT 🚨\n"
            f"Severity: {violation_obj.severity}\n"
            f"Worker ID: {violation_obj.worker_id}\n"
            f"Missing PPE: {items_str}\n"
            f"Camera Location: {violation_obj.camera_id}\n"
            f"Zone Area: {violation_obj.zone_id}\n"
            f"Time of Occurrence: {violation_obj.timestamp.strftime('%Y-%m-%d %H:%M:%S')} UTC\n"
            f"Compliance Score: {violation_obj.compliance_score}%\n"
        )
        
        # Trigger non-blocking async dispatch task
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(self._async_dispatch_pipeline(violation_obj.id, msg_body, image_path))
        else:
            asyncio.run(self._async_dispatch_pipeline(violation_obj.id, msg_body, image_path))

    async def _async_dispatch_pipeline(self, violation_id: int, message_body: str, image_path: Optional[str]) -> None:
        """
        Runs alert channels sequentially, tracks delivery statuses, and commits logs to database.
        """
        channels_sent = []
        delivery_failures = []
        
        # 1. Slack Webhook Dispatch
        if settings.SLACK_WEBHOOK_URL:
            success = await self._send_slack(settings.SLACK_WEBHOOK_URL, message_body)
            if success:
                channels_sent.append("slack")
            else:
                delivery_failures.append("slack")
        else:
            logger.debug("Slack notifications disabled (Webhook URL not set).")

        # 2. Telegram Bot API Dispatch
        if settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID:
            success = await self._send_telegram(settings.TELEGRAM_BOT_TOKEN, settings.TELEGRAM_CHAT_ID, message_body)
            if success:
                channels_sent.append("telegram")
            else:
                delivery_failures.append("telegram")

        # 3. SMTP Email Dispatch
        if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
            success = await self._send_email(
                subject=f"[PPE ALERT] {settings.PROJECT_NAME} - Severity escalation",
                body=message_body,
                recipient=settings.SUPERVISOR_EMAIL,
                image_path=image_path
            )
            if success:
                channels_sent.append("email")
            else:
                delivery_failures.append("email")

        # 4. Twilio SMS Dispatch
        if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN:
            success = await self._send_twilio_sms(message_body)
            if success:
                channels_sent.append("sms")
            else:
                delivery_failures.append("sms")
                
        # 5. Twilio WhatsApp Dispatch
        if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.SUPERVISOR_WHATSAPP_NUMBER:
            success = await self._send_twilio_whatsapp(message_body)
            if success:
                channels_sent.append("whatsapp")
            else:
                delivery_failures.append("whatsapp")

        # If no real channels configured, fallback to simulation logger
        if not channels_sent and not delivery_failures:
            logger.info(f"[SIMULATED ALERT] {message_body}")
            channels_sent.append("simulation (stdout)")

        # Save record of sent alerts
        alert_status = "FAILED" if delivery_failures and not channels_sent else "SENT"
        sent_channels_str = ", ".join(channels_sent) if channels_sent else "none"
        
        alert_log = Alert(
            violation_id=violation_id,
            channels_sent=sent_channels_str,
            message=message_body,
            status=alert_status,
            timestamp=datetime.utcnow()
        )
        
        try:
            self.alert_repo.create(alert_log)
        except Exception as e:
            logger.error(f"Failed to log alert transmission to database: {e}")

    async def _send_slack(self, webhook_url: str, message: str) -> bool:
        """
        Sends alert card notification payload via HTTP POST to Slack.
        """
        try:
            payload = json.dumps({"text": message}).encode("utf-8")
            req = urllib.request.Request(
                webhook_url,
                data=payload,
                headers={"Content-Type": "application/json"}
            )
            # Run blocking I/O in executor to remain async-friendly
            def _post():
                with urllib.request.urlopen(req, timeout=5) as response:
                    return response.status == 200
            
            return await asyncio.get_event_loop().run_in_executor(None, _post)
        except Exception as e:
            logger.error(f"Slack webhook push failure: {e}")
            return False

    async def _send_telegram(self, token: str, chat_id: str, message: str) -> bool:
        """
        Sends alert text message via Telegram Bot HTTP request.
        """
        try:
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            payload = json.dumps({
                "chat_id": chat_id,
                "text": message
            }).encode("utf-8")
            
            req = urllib.request.Request(
                url,
                data=payload,
                headers={"Content-Type": "application/json"}
            )
            
            def _post():
                with urllib.request.urlopen(req, timeout=5) as response:
                    return response.status == 200
            
            return await asyncio.get_event_loop().run_in_executor(None, _post)
        except Exception as e:
            logger.error(f"Telegram alert push failure: {e}")
            return False

    async def _send_email(self, subject: str, body: str, recipient: str, image_path: Optional[str]) -> bool:
        """
        Sends email with text and image frames attachments using smtplib TLS.
        """
        try:
            msg = MIMEMultipart()
            msg["From"] = settings.SENDER_EMAIL
            msg["To"] = recipient
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))
            
            # Attach image if present
            if image_path and os.path.exists(image_path):
                try:
                    with open(image_path, "rb") as f:
                        img_data = f.read()
                    image = MIMEImage(img_data, name=os.path.basename(image_path))
                    msg.attach(image)
                except Exception as img_err:
                    logger.error(f"Could not attach image frame to alert email: {img_err}")
            
            def _smtp_send():
                with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT, timeout=8) as server:
                    server.starttls()
                    server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                    server.sendmail(settings.SENDER_EMAIL, [recipient], msg.as_string())
                return True
                
            return await asyncio.get_event_loop().run_in_executor(None, _smtp_send)
        except Exception as e:
            logger.error(f"SMTP email transmission failure: {e}")
            return False

    async def _send_twilio_sms(self, message: str) -> bool:
        """
        Dispatches SMS via Twilio Client.
        """
        try:
            from twilio.rest import Client
            
            def _twilio_send():
                client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
                sms = client.messages.create(
                    body=message,
                    from_=settings.TWILIO_PHONE_NUMBER,
                    to=settings.SUPERVISOR_PHONE_NUMBER
                )
                return sms.sid is not None
                
            return await asyncio.get_event_loop().run_in_executor(None, _twilio_send)
        except Exception as e:
            logger.error(f"Twilio SMS transmission failure: {e}")
            return False

    async def _send_twilio_whatsapp(self, message: str) -> bool:
        """
        Dispatches WhatsApp text via Twilio sandbox or numbers.
        """
        try:
            from twilio.rest import Client
            
            def _whatsapp_send():
                client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
                wa = client.messages.create(
                    body=message,
                    from_=settings.WHATSAPP_FROM_NUMBER,
                    to=settings.SUPERVISOR_WHATSAPP_NUMBER
                )
                return wa.sid is not None
                
            return await asyncio.get_event_loop().run_in_executor(None, _whatsapp_send)
        except Exception as e:
            logger.error(f"Twilio WhatsApp transmission failure: {e}")
            return False
