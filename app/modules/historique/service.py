from abc import ABC, abstractmethod

from app.modules.colis.enums import Statut
from app.modules.historique.schemas import HistoriqueResponse


class HistoriqueService(ABC):

    @abstractmethod
    def find_by_colis(
        self,
        colis_id: int
    ) -> list[HistoriqueResponse]:
        pass

    @abstractmethod
    def create(
        self,
        id_colis: int,
        statut: Statut,
        commentaire: str | None = None
    ) -> HistoriqueResponse:
        pass