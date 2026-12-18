from abc import ABC, abstractmethod

from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)


class ZoneService(ABC):

    @abstractmethod
    def find_by_id(self, zone_id: int) -> ZoneResponse:
        pass

    @abstractmethod
    def find_all(
        self,
        offset: int = 0,
        limit: int = 10
    ) -> tuple[list[ZoneResponse], int]:
        pass

    @abstractmethod
    def create(self, schema: ZoneCreate) -> ZoneResponse:
        pass

    @abstractmethod
    def update(
        self,
        zone_id: int,
        schema: ZoneUpdate
    ) -> ZoneResponse:
        pass

    @abstractmethod
    def delete(self, zone_id: int) -> None:
        pass