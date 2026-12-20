from sqlalchemy.exc import IntegrityError

from app.core.database import is_unique_violation
from app.modules.colis.service import ColisReferenceService
from app.modules.livreurs.service import LivreurReferenceService
from app.modules.zones.exceptions import (
    ZoneNotFoundException,
    ZoneInUseException,
    CodePostalAlreadyExistsException
)
from app.modules.zones.mapper import ZoneMapper
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate
from app.modules.zones.service import ZoneService


class ZoneServiceImpl(ZoneService):

    def __init__(
        self,
        repository: ZoneRepository,
        colis: ColisReferenceService,
        livreurs: LivreurReferenceService
    ):
        self.repository = repository
        self.colis = colis
        self.livreurs = livreurs

    def _get_zone(self, zone_id: int, lock: bool = False):
        zone = self.repository.find_by_id(zone_id, lock=lock)
        if zone is None:
            raise ZoneNotFoundException()
        return zone

    def find_by_id(self, zone_id: int):
        zone = self._get_zone(zone_id)
        return ZoneMapper.to_response(zone)

    def find_all(self, offset: int = 0, limit: int = 10):
        items, total = self.repository.find_all(offset, limit)
        return [ZoneMapper.to_response(item) for item in items], total

    def _save(self, zone):
        # La contrainte UNIQUE protège aussi deux créations simultanées.
        try:
            self.repository.save(zone)
        except IntegrityError as exc:
            if is_unique_violation(exc):
                raise CodePostalAlreadyExistsException() from exc
            raise
        return ZoneMapper.to_response(zone)

    def create(self, schema: ZoneCreate):
        with self.repository.db.begin():
            zone = ZoneMapper.to_model(schema)
            return self._save(zone)

    def update(self, zone_id: int, schema: ZoneUpdate):
        with self.repository.db.begin():
            zone = self._get_zone(zone_id, lock=True)
            ZoneMapper.update_model(zone, schema)
            return self._save(zone)

    def delete(self, zone_id: int):
        """Supprime la zone seulement si aucun livreur ou colis ne lui est lié."""
        with self.repository.db.begin():
            zone = self._get_zone(zone_id, lock=True)
            if self.livreurs.exists_by_zone(zone_id) or self.colis.exists_by_zone(zone_id):
                raise ZoneInUseException()
            self.repository.delete(zone)
