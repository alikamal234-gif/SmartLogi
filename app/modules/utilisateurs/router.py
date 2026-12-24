from fastapi import APIRouter, Depends

from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.modules.utilisateurs.repository import (
    UtilisateurRepository
)

from app.modules.utilisateurs.service import (
    UtilisateurService
)

from app.modules.utilisateurs.shemas import TokenResponse
from app.core.dependencies import get_utilisateur_connecte
from app.modules.utilisateurs.model import Utilisateur
from app.modules.utilisateurs.shemas import UtilisateurResponse
from app.modules.utilisateurs.mapper import to_response

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    repository = UtilisateurRepository(db)

    service = UtilisateurService(repository)

    return service.login(
        email=form_data.username,
        password=form_data.password
    )


@router.get("/me", response_model=UtilisateurResponse)
def get_me(
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte)
):
    return to_response(utilisateur)