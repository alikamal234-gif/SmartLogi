from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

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


class UtilisateurCreate(BaseModel, extra="forbid"):
    email: EmailStr
    mot_de_passe: str = Field(min_length=8, max_length=72, repr=False)
    role: RoleUtilisateur
    id_livreur: int | None = Field(default=None, gt=0)
    id_client_expediteur: int | None = Field(default=None, gt=0)

    @field_validator("mot_de_passe")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Le mot de passe dépasse 72 octets")
        return value

    @model_validator(mode="after")
    def verifier_fiche(self):
        if (self.id_livreur is not None) != (self.role == RoleUtilisateur.LIVREUR):
            raise ValueError("Seul un livreur doit avoir un id_livreur")
        if (self.id_client_expediteur is not None) != (self.role == RoleUtilisateur.CLIENT):
            raise ValueError("Seul un client doit avoir un id_client_expediteur")
        return self
