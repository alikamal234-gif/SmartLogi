from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict, field_serializer

from app.core.schemas import PartialUpdate
from app.modules.colis.enums import Statut, Priorite


class ColisBase(BaseModel, extra="forbid"):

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

    priorite: Priorite = Priorite.NORMALE


class ColisUpdate(PartialUpdate):

    description: str | None = Field(default=None, min_length=1, max_length=500)
    poids: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    ville_destination: str | None = Field(default=None, min_length=1, max_length=100)
    id_destinataire: int | None = Field(default=None, gt=0)
    id_zone: int | None = Field(default=None, gt=0)


class ColisAffectation(BaseModel, extra="forbid"):

    id_livreur: int = Field(gt=0)


class ColisStatutUpdate(BaseModel, extra="forbid"):

    statut: Statut
    commentaire: str | None = Field(
        default=None,
        max_length=500
    )


class ColisPrioriteUpdate(BaseModel, extra="forbid"):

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

    @field_serializer("poids")
    def format_poids(self, poids: Decimal) -> str:
        """Affiche toujours le poids en kg avec deux décimales."""
        return f"{poids:.2f}"


class SuiviEtapeResponse(BaseModel):

    statut: Statut
    date_changement: datetime

    model_config = ConfigDict(from_attributes=True)


class SuiviResponse(BaseModel):

    numero_suivi: str
    statut: Statut
    priorite: Priorite
    ville_destination: str
    date_creation: datetime
    etapes: list[SuiviEtapeResponse]
