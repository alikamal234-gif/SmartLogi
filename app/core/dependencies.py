import jwt

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.core.exceptions import UnauthorizedException

from app.modules.utilisateurs.model import Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository

from app.core.exceptions import ForbiddenException
from app.modules.utilisateurs.model import RoleUtilisateur

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login",
    auto_error=False
)


def get_utilisateur_connecte(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Utilisateur:

    if not token:
        raise UnauthorizedException("Token manquant")

    try:
        payload = decode_access_token(token)
        utilisateur_id = int(payload["sub"])

    except jwt.ExpiredSignatureError:
        raise UnauthorizedException("Token expiré")

    except (jwt.InvalidTokenError, KeyError, ValueError, TypeError):
        raise UnauthorizedException("Token invalide")

    repository = UtilisateurRepository(db)

    utilisateur = repository.get_by_id(utilisateur_id)

    if utilisateur is None:
        raise UnauthorizedException("Utilisateur introuvable")

    return utilisateur


def get_gestionnaire(
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte)
) -> Utilisateur:

    if utilisateur.role != RoleUtilisateur.GESTIONNAIRE:
        raise ForbiddenException("Accès réservé au gestionnaire")

    return utilisateur


def get_gestionnaire_ou_client(
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte)
) -> Utilisateur:

    if utilisateur.role not in (
        RoleUtilisateur.GESTIONNAIRE,
        RoleUtilisateur.CLIENT
    ):
        raise ForbiddenException("Accès interdit")

    return utilisateur


def get_livreur_proprietaire(
    livreur_id: int,
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte)
) -> Utilisateur:

    if utilisateur.role != RoleUtilisateur.LIVREUR:
        raise ForbiddenException("Accès réservé au livreur")

    if utilisateur.id_livreur != livreur_id:
        raise ForbiddenException("Accès interdit à ce livreur")

    return utilisateur

def get_client_proprietaire(
    client_id: int,
    utilisateur: Utilisateur = Depends(get_utilisateur_connecte)
) -> Utilisateur:

    if utilisateur.role != RoleUtilisateur.CLIENT:
        raise ForbiddenException("Accès réservé au client")

    if utilisateur.id_client_expediteur != client_id:
        raise ForbiddenException("Accès interdit à ce client")

    return utilisateur