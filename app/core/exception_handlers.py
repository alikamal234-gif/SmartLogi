import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.core.exceptions import SDMSException

logger = logging.getLogger(__name__)


def error_response(code: int, message: str, headers=None):
    return JSONResponse(
        status_code=code,
        content={"error": {"code": code, "message": message}},
        headers=headers
    )


def sdms_exception_handler(request: Request, exc: SDMSException):
    headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
    return error_response(exc.status_code, exc.message, headers)


def validation_exception_handler(request: Request, exc: RequestValidationError):
    return error_response(422, "Données invalides")


def http_exception_handler(request: Request, exc: HTTPException):
    return error_response(exc.status_code, str(exc.detail), exc.headers)


def global_exception_handler(request: Request, exc: Exception):
    logger.error("Erreur interne du serveur", exc_info=exc)
    return error_response(500, "Erreur interne du serveur")
