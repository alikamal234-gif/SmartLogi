from fastapi import FastAPI, Depends
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from sqlalchemy import text
from app.core.logger import setup_logging
from app.core.config import APP_NAME
from app.core.database import engine
from app.core.exceptions import SDMSException
from app.core.schemas import ErrorResponse
from app.modules.chatbot.router import router as chatbot_router
from app.modules.zones.router import router as zone_router
from app.modules.livreurs.router import router as livreur_router
from app.modules.expediteurs.router import router as client_router
from app.modules.destinataires.router import router as destinataire_router
from app.modules.colis.router import (
    gestion_router,
    client_router as colis_client_router,
    livreur_router as colis_livreur_router,
    suivi_router
)

from app.core.dependencies import (
    get_utilisateur_connecte,
    get_gestionnaire,
    get_client_proprietaire,
    get_livreur_proprietaire
)
from app.modules.historique.router import router as historique_router
from app.modules.utilisateurs.router import (
    router as auth_router,
    utilisateur_router
)
from app.core.exception_handlers import (
    sdms_exception_handler,
    validation_exception_handler,
    http_exception_handler,
    global_exception_handler
)

setup_logging()

app = FastAPI(
    title=APP_NAME,
    description="Gestion des livraisons. Utilisez Authorize avec votre email et votre mot de passe.",
    responses={
        422: {"model": ErrorResponse, "description": "Données invalides"},
        500: {"model": ErrorResponse, "description": "Erreur interne du serveur"}
    }
)

app.include_router(auth_router)
app.include_router(
    utilisateur_router,
    dependencies=[Depends(get_gestionnaire)]
)
app.include_router(zone_router)

app.include_router(
    client_router,
    dependencies=[Depends(get_gestionnaire)]
)

app.include_router(
    livreur_router,
    dependencies=[Depends(get_gestionnaire)]
)

app.include_router(destinataire_router)

app.include_router(
    gestion_router,
    dependencies=[Depends(get_gestionnaire)]
)

app.include_router(
    colis_client_router,
    dependencies=[Depends(get_client_proprietaire)]
)

app.include_router(
    colis_livreur_router,
    dependencies=[Depends(get_livreur_proprietaire)]
)

app.include_router(suivi_router)
app.include_router(chatbot_router)

app.include_router(
    historique_router,
    dependencies=[Depends(get_gestionnaire)]
)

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


@app.get("/", dependencies=[Depends(get_utilisateur_connecte)])
def home():
    return {"message": "Welcome to SmartLogi API"}


@app.get("/health", dependencies=[Depends(get_gestionnaire)])
def health():

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {"database": "connected"}
