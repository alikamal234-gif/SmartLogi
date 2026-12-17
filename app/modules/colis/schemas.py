from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from datetime import datetime

from app.modules.colis.enums import Statut, Priorite


class ColisBase(BaseModel):

    description: str = Field(min_length=1, max_length=500)

    poids: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2
    )

    ville_destination: str = Field(
        min_length=1,
        max_length=100
    )

    id_destinataire: int = Field(gt=0)
    id_zone: int = Field(gt=0)


class ColisCreate(ColisBase):

    id_client_expediteur: int = Field(gt=0)
    priorite: Priorite = Priorite.NORMALE


class ColisUpdate(ColisBase):
    pass


class ColisAffectation(BaseModel):

    id_livreur: int = Field(gt=0)


class ColisStatutUpdate(BaseModel):

    statut: Statut
    commentaire: str | None = Field(
        default=None,
        max_length=500
    )


class ColisPrioriteUpdate(BaseModel):

    priorite: Priorite


class ColisResponse(ColisBase):

    id: int
    numero_suivi: str
    statut: Statut
    priorite: Priorite
    date_creation: datetime
    chemin_preuve_livraison: str | None
    id_client_expediteur: int
    id_livreur: int | None

    model_config = ConfigDict(from_attributes=True)