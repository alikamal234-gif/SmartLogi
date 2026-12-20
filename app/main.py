from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from sqlalchemy import text
from app.core.logger import setup_logging
from app.core.config import APP_NAME
from app.core.database import engine
from app.core.exceptions import SDMSException
from app.core.schemas import ErrorResponse
from app.modules.zones.router import router as zone_router
from app.modules.livreurs.router import router as livreur_router
from app.modules.expediteurs.router import router as client_router
from app.modules.destinataires.router import router as destinataire_router
from app.modules.colis.router import router as colis_router
from app.modules.historique.router import router as historique_router

from app.core.exception_handlers import (
    sdms_exception_handler,
    validation_exception_handler,
    http_exception_handler,
    global_exception_handler
)

setup_logging()

app = FastAPI(
    title=APP_NAME,
    description="Gestion des livraisons. L'acteur est identifié dans l'URL.",
    responses={
        422: {"model": ErrorResponse, "description": "Données invalides"},
        500: {"model": ErrorResponse, "description": "Erreur interne du serveur"}
    }
)

app.include_router(zone_router)
app.include_router(livreur_router)
app.include_router(client_router)
app.include_router(destinataire_router)
app.include_router(colis_router)
app.include_router(historique_router)

app.add_exception_handler(
    SDMSException,
    sdms_exception_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.add_exception_handler(
    HTTPException,
    http_exception_handler
)

app.add_exception_handler(
    Exception,
    global_exception_handler
)


@app.get("/")
def home():
    return {"message": "Welcome to SmartLogi API"}


@app.get("/health")
def health():

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {"database": "connected"}
