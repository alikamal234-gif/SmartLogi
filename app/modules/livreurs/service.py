from abc import ABC, abstractmethod

from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurUpdate,
    LivreurResponse
)


class LivreurService(ABC):

    @abstractmethod
    def a_des_colis_non_livres(self, livreur_id: int) -> bool:
        pass

    @abstractmethod
    def find_by_id(self, livreur_id: int, lock: bool = False) -> LivreurResponse:
        pass

    @abstractmethod
    def find_all(
        self,
        offset: int = 0,
        limit: int = 10,
        id_zone: int | None = None,
        keyword: str | None = None
    ) -> tuple[list[LivreurResponse], int]:
        pass

    @abstractmethod
    def create(self, schema: LivreurCreate) -> LivreurResponse:
        pass

    @abstractmethod
    def update(
        self,
        livreur_id: int,
        schema: LivreurUpdate
    ) -> LivreurResponse:
        pass

    @abstractmethod
    def delete(self, livreur_id: int) -> None:
        pass


class LivreurReferenceService(ABC):

    @abstractmethod
    def exists_by_zone(self, zone_id: int) -> bool:
        pass
