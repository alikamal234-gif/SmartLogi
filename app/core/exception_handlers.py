import logging

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from app.core.exceptions import SDMSException


logger = logging.getLogger(__name__)


def sdms_exception_handler(request: Request, exc: SDMSException):

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": exc.status_code,
            "message": exc.message
        }
    )


def validation_exception_handler(request: Request, exc: RequestValidationError):

    return JSONResponse(
        status_code=422,
        content={
            "status": 422,
            "message": "Données invalides"
        }
    )


def http_exception_handler(request: Request, exc: HTTPException):

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": exc.status_code,
            "message": str(exc.detail)
        },
        headers=exc.headers
    )


def global_exception_handler(request: Request, exc: Exception):

    logger.error("Erreur interne du serveur", exc_info=exc)

    return JSONResponse(
        status_code=500,
        content={
            "status": 500,
            "message": "Erreur interne du serveur"
        }
    )