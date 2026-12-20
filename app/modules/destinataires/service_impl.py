from app.modules.colis.service import ColisReferenceService
from app.modules.destinataires.exceptions import (
    DestinataireNotFoundException,
    DestinataireInUseException
)
from app.modules.destinataires.mapper import DestinataireMapper
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireUpdate
from app.modules.destinataires.service import DestinataireService


class DestinataireServiceImpl(DestinataireService):

    def __init__(
        self,
        repository: DestinataireRepository,
        colis: ColisReferenceService
    ):
        self.repository = repository
        self.colis = colis

    def _get_destinataire(self, destinataire_id: int, lock: bool = False):
        destinataire = self.repository.find_by_id(destinataire_id, lock=lock)
        if destinataire is None:
            raise DestinataireNotFoundException()
        return destinataire

    def find_by_id(self, destinataire_id: int):
        destinataire = self._get_destinataire(destinataire_id)
        return DestinataireMapper.to_response(destinataire)

    def find_all(self, offset: int = 0, limit: int = 10):
        items, total = self.repository.find_all(offset, limit)
        return [DestinataireMapper.to_response(item) for item in items], total

    def _save(self, destinataire):
        self.repository.save(destinataire)
        return DestinataireMapper.to_response(destinataire)

    def create(self, schema: DestinataireCreate):
        with self.repository.db.begin():
            destinataire = DestinataireMapper.to_model(schema)
            return self._save(destinataire)

    def update(self, destinataire_id: int, schema: DestinataireUpdate):
        with self.repository.db.begin():
            destinataire = self._get_destinataire(destinataire_id, lock=True)
            DestinataireMapper.update_model(destinataire, schema)
            return self._save(destinataire)

    def delete(self, destinataire_id: int):
        """Supprime le destinataire seulement si aucun colis ne lui est lié."""
        with self.repository.db.begin():
            destinataire = self._get_destinataire(destinataire_id, lock=True)
            if self.colis.exists_by_destinataire(destinataire_id):
                raise DestinataireInUseException()
            self.repository.delete(destinataire)
