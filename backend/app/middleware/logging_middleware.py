import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("ppe_detection.request_logger")

class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Standard request logging middleware. Tracks execution duration and status codes.
    """
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log incoming request metadata
        client_host = request.client.host if request.client else "unknown"
        logger.info(f"Incoming: {request.method} {request.url.path} from {client_host}")
        
        try:
            response = await call_next(request)
            duration = (time.time() - start_time) * 1000  # in ms
            logger.info(f"Outgoing: {request.method} {request.url.path} - Status: {response.status_code} - Duration: {duration:.2f}ms")
            return response
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            logger.error(f"Failed: {request.method} {request.url.path} - Exception: {str(e)} - Duration: {duration:.2f}ms")
            raise e
