import logging
import uuid
from sqlalchemy.exc import InterfaceError, OperationalError
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse

logger = logging.getLogger(__name__)


class AppError(Exception):
    status, code, message = 400, "bad_request", "Bad request"

    def __init__(self, message: str | None = None):
        self.message = message or self.message
        super().__init__(self.message)


class UnauthorizedError(AppError):
    status, code, message = 401, "unauthorized", "Invalid credentials"


class ForbiddenError(AppError):
    status, code, message = 403, "forbidden", "Forbidden"


class NotFoundError(AppError):
    status, code, message = 404, "not_found", "Resource not found"


class ConflictError(AppError):
    status, code, message = 409, "conflict", "Resource already exists"


def _reply(request: Request, status: int, code: str, message: str, details=None):
    if request.url.path.startswith("/iclock"):  # terminals only understand text
        return PlainTextResponse("ERROR", status_code=status)
    error = {"code": code, "message": message, "request_id": str(uuid.uuid4())}
    if details:
        error["details"] = details
    return JSONResponse({"error": error}, status_code=status)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error(request: Request, exc: AppError):
        return _reply(request, exc.status, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError):
        details = [{"field": ".".join(map(str, e["loc"])), "problem": e["type"]}
                   for e in exc.errors()]
        return _reply(request, 422, "validation_error", "Invalid input", details)

    @app.exception_handler(Exception)
    async def unexpected(request: Request, exc: Exception):
        logger.exception("Unhandled error on %s", request.url.path)
        return _reply(request, 500, "internal_error", "Something went wrong")

    # New: no decorator here, the loop registers it
    async def database_down(request: Request, exc: Exception):
        logger.error("Database unavailable on %s (%s). Is Docker running?",
                     request.url.path, type(exc).__name__)
        return _reply(request, 503, "service_unavailable", "Service temporarily unavailable")

    for error in (ConnectionError, TimeoutError, InterfaceError, OperationalError):
        app.add_exception_handler(error, database_down)