from abc import ABC, abstractmethod

from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireUpdate,
    DestinataireResponse
)


class DestinataireService(ABC):

    @abstractmethod
    def find_by_id(
        self,
        destinataire_id: int
    ) -> DestinataireResponse:
        pass

    @abstractmethod
    def find_all(
        self,
        offset: int = 0,
        limit: int = 10
    ) -> tuple[list[DestinataireResponse], int]:
        pass

    @abstractmethod
    def create(
        self,
        schema: DestinataireCreate
    ) -> DestinataireResponse:
        pass

    @abstractmethod
    def update(
        self,
        destinataire_id: int,
        schema: DestinataireUpdate
    ) -> DestinataireResponse:
        pass

    @abstractmethod
    def delete(self, destinataire_id: int) -> None:
        pass