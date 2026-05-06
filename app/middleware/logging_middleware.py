"""Request logging middleware"""
import logging
from time import time
from fastapi import Request

logger = logging.getLogger(__name__)


class LoggingMiddleware:
    """Middleware to log HTTP requests and responses"""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, request: Request, call_next):
        request_start = time()
        
        # Log request
        logger.info(f"{request.method} {request.url.path} - Client: {request.client.host if request.client else 'unknown'}")
        
        response = await call_next(request)
        
        # Log response
        process_time = time() - request_start
        logger.info(
            f"{request.method} {request.url.path} - Status: {response.status_code} - Duration: {process_time:.3f}s"
        )
        
        response.headers["X-Process-Time"] = str(process_time)
        return response
