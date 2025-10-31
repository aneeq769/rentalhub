import time
import logging
from typing import Callable
from django.http import HttpRequest, HttpResponse

logger = logging.getLogger(__name__)

### 5.New RequestLoggingMiddleware logs method, path, user (or anonymous), status, and duration in ms.This middleware tracks every request → measures how long it took → logs the info (method, path, user, duration). It’s useful for monitoring performance and debugging.
class RequestLoggingMiddleware:
	def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]):
		self.get_response = get_response

	def __call__(self, request: HttpRequest) -> HttpResponse:
		start = time.perf_counter()
		response = self.get_response(request)
		duration_ms = (time.perf_counter() - start) * 1000
		user_repr = request.user.username if getattr(request, 'user', None) and request.user.is_authenticated else 'anonymous'
		logger.info(
			"%s %s user=%s status=%s duration_ms=%.2f",
			request.method,
			request.get_full_path(),
			user_repr,
			getattr(response, 'status_code', 'NA'),
			duration_ms,
		)
		return response
