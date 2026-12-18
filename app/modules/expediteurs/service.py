from abc import ABC, abstractmethod

from app.modules.expediteurs.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
    ClientExpediteurResponse
)


class ClientExpediteurService(ABC):

    @abstractmethod
    def find_by_id(
        self,
        client_id: int
    ) -> ClientExpediteurResponse:
        pass

    @abstractmethod
    def find_all(
        self,
        offset: int = 0,
        limit: int = 10,
        keyword: str | None = None
    ) -> tuple[list[ClientExpediteurResponse], int]:
        pass

    @abstractmethod
    def create(
        self,
        schema: ClientExpediteurCreate
    ) -> ClientExpediteurResponse:
        pass

    @abstractmethod
    def update(
        self,
        client_id: int,
        schema: ClientExpediteurUpdate
    ) -> ClientExpediteurResponse:
        pass

    @abstractmethod
    def delete(self, client_id: int) -> None:
        pass