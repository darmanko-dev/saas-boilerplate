import logging
import time

from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class RequestTimingMiddleware(MiddlewareMixin):
    """Log slow requests (> 1s)."""

    def process_request(self, request):
        request._start_time = time.time()

    def process_response(self, request, response):
        if hasattr(request, "_start_time"):
            duration = time.time() - request._start_time
            if duration > 1.0:
                logger.warning(
                    "Slow request: %s %s took %.2fs",
                    request.method,
                    request.path,
                    duration,
                )
        return response


class SetCurrentUserMiddleware(MiddlewareMixin):
    """Store current user in thread-local for audit fields."""

    def process_request(self, request):
        from apps.common.utils import _thread_locals

        _thread_locals.current_user = getattr(request, "user", None)
