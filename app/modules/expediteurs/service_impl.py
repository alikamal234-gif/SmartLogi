from sqlalchemy.exc import IntegrityError

from app.core.database import is_unique_violation
from app.core.exceptions import ConflictException
from app.modules.colis.service import ColisReferenceService
from app.modules.expediteurs.exceptions import (
    ClientExpediteurNotFoundException,
    ClientExpediteurInUseException,
    EmailAlreadyExistsException
)
from app.modules.expediteurs.mapper import ClientExpediteurMapper
from app.modules.expediteurs.repository import ClientExpediteurRepository
from app.modules.expediteurs.schemas import ClientExpediteurCreate, ClientExpediteurUpdate
from app.modules.expediteurs.service import ClientExpediteurService


class ClientExpediteurServiceImpl(ClientExpediteurService):

    def __init__(
        self,
        repository: ClientExpediteurRepository,
        colis: ColisReferenceService
    ):
        self.repository = repository
        self.colis = colis

    def _get_client(self, client_id: int, lock: bool = False):
        client = self.repository.find_by_id(client_id, lock=lock)
        if client is None:
            raise ClientExpediteurNotFoundException()
        return client

    def find_by_id(self, client_id: int):
        client = self._get_client(client_id)
        return ClientExpediteurMapper.to_response(client)

    def find_all(
        self,
        offset: int = 0,
        limit: int = 10,
        keyword: str | None = None
    ):
        items, total = self.repository.find_all(offset, limit, keyword)
        return [ClientExpediteurMapper.to_response(item) for item in items], total

    def _save(self, client):
        # La contrainte UNIQUE protège aussi deux créations simultanées.
        try:
            self.repository.save(client)
        except IntegrityError as exc:
            if is_unique_violation(exc):
                raise EmailAlreadyExistsException() from exc
            raise
        return ClientExpediteurMapper.to_response(client)

    def create(self, schema: ClientExpediteurCreate):
        with self.repository.db.begin():
            client = ClientExpediteurMapper.to_model(schema)
            return self._save(client)

    def update(self, client_id: int, schema: ClientExpediteurUpdate):
        with self.repository.db.begin():
            client = self._get_client(client_id, lock=True)
            ClientExpediteurMapper.update_model(client, schema)
            return self._save(client)

    def delete(self, client_id: int):
        """Supprime le client seulement si aucun colis ne lui est lié."""
        with self.repository.db.begin():
            client = self._get_client(client_id, lock=True)
            if client.compte is not None:
                raise ConflictException("Supprimez d'abord le compte du client")
            if self.colis.exists_by_client(client_id):
                raise ClientExpediteurInUseException()
            self.repository.delete(client)
