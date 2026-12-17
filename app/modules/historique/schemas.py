from pydantic import BaseModel, ConfigDict
from datetime import datetime

from app.modules.colis.enums import Statut


class HistoriqueResponse(BaseModel):

    id: int
    id_colis: int
    statut: Statut
    date_changement: datetime
    commentaire: str | None

    model_config = ConfigDict(from_attributes=True)