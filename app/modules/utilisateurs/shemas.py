from datetime import datetime

from pydantic import BaseModel

from app.modules.utilisateurs.model import RoleUtilisateur


class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"


class UtilisateurResponse(BaseModel):

    id: int
    email: str
    role: RoleUtilisateur
    date_creation: datetime
    id_livreur: int | None = None
    id_client_expediteur: int | None = None