from abc import ABC, abstractmethod

from app.modules.colis.enums import Statut, Priorite

from app.modules.colis.schemas import (
    ColisCreate,
    ColisUpdate,
    ColisResponse,
    ColisAffectation,
    ColisStatutUpdate,
    ColisPrioriteUpdate
)

from app.modules.historique.schemas import HistoriqueResponse


class ColisService(ABC):

    @abstractmethod
    def find_by_id(self, colis_id: int) -> ColisResponse:
        pass

    @abstractmethod
    def find_all(
        self,
        offset: int = 0,
        limit: int = 10,
        statut: Statut | None = None,
        priorite: Priorite | None = None,
        id_zone: int | None = None,
        id_livreur: int | None = None,
        id_client_expediteur: int | None = None,
        ville_destination: str | None = None,
        en_cours: bool | None = None,
        keyword: str | None = None,
        sort_by: str = "id",
        descending: bool = False
    ) -> tuple[list[ColisResponse], int]:
        pass

    @abstractmethod
    def create(
        self,
        client_id: int,
        schema: ColisCreate
    ) -> ColisResponse:
        pass

    @abstractmethod
    def update(
        self,
        colis_id: int,
        schema: ColisUpdate
    ) -> ColisResponse:
        pass

    @abstractmethod
    def delete(self, colis_id: int) -> None:
        pass

    @abstractmethod
    def assign_livreur(
        self,
        colis_id: int,
        schema: ColisAffectation
    ) -> ColisResponse:
        pass

    @abstractmethod
    def update_statut(
        self,
        livreur_id: int,
        colis_id: int,
        schema: ColisStatutUpdate
    ) -> ColisResponse:
        pass

    @abstractmethod
    def update_priorite(
        self,
        colis_id: int,
        schema: ColisPrioriteUpdate
    ) -> ColisResponse:
        pass

    @abstractmethod
    def upload_proof(
        self,
        livreur_id: int,
        colis_id: int,
        filename: str,
        content_type: str | None,
        content: bytes
    ) -> ColisResponse:
        pass

    @abstractmethod
    def find_by_client(
        self,
        client_id: int,
        offset: int = 0,
        limit: int = 10,
        statut: Statut | None = None,
        priorite: Priorite | None = None,
        en_cours: bool | None = None
    ) -> tuple[list[ColisResponse], int]:
        pass

    @abstractmethod
    def find_by_livreur(
        self,
        livreur_id: int,
        offset: int = 0,
        limit: int = 10,
        statut: Statut | None = None,
        priorite: Priorite | None = None,
        id_zone: int | None = None,
        ville_destination: str | None = None
    ) -> tuple[list[ColisResponse], int]:
        pass

    @abstractmethod
    def track(
        self,
        numero_suivi: str
    ) -> tuple[ColisResponse, list[HistoriqueResponse]]:
        pass


class ColisReferenceService(ABC):

    @abstractmethod
    def exists_by_id(self, colis_id: int) -> bool:
        pass

    @abstractmethod
    def exists_by_zone(self, zone_id: int) -> bool:
        pass

    @abstractmethod
    def exists_by_livreur(self, livreur_id: int) -> bool:
        pass

    @abstractmethod
    def exists_by_client(self, client_id: int) -> bool:
        pass

    @abstractmethod
    def exists_by_destinataire(self, destinataire_id: int) -> bool:
        pass

    @abstractmethod
    def exists_non_livre_by_livreur(self, livreur_id: int) -> bool:
        pass