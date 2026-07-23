import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from prometheus_client import Counter, Histogram

logger = logging.getLogger("ppe_detection.prometheus_middleware")

# Define Prometheus metrics
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total number of HTTP requests processed",
    ["method", "endpoint", "status"]
)

REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"]
)

class PrometheusMiddleware(BaseHTTPMiddleware):
    """
    Middleware that captures http request latencies and error count tallies
    to make them available for Prometheus scraping.
    """
    async def dispatch(self, request: Request, call_next):
        # Exclude metrics scraping endpoint itself to prevent data loops
        path = request.url.path
        if path == "/metrics" or path == "/favicon.ico":
            return await call_next(request)

        method = request.method
        start_time = time.time()
        
        try:
            response = await call_next(request)
            duration = time.time() - start_time
            
            # Record metrics
            status_code = str(response.status_code)
            REQUEST_COUNT.labels(method=method, endpoint=path, status=status_code).inc()
            REQUEST_LATENCY.labels(method=method, endpoint=path).observe(duration)
            
            return response
        except Exception as e:
            duration = time.time() - start_time
            REQUEST_COUNT.labels(method=method, endpoint=path, status="500").inc()
            REQUEST_LATENCY.labels(method=method, endpoint=path).observe(duration)
            logger.error(f"Prometheus Middleware caught unhandled error: {e}")
            raise e
