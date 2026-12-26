from app.core.exceptions import ConflictException
from app.modules.colis.service import ColisReferenceService
from app.modules.zones.service import ZoneService
from app.modules.livreurs.exceptions import (
    LivreurNotFoundException,
    LivreurInUseException,
    LivreurZoneChangeException
)
from app.modules.livreurs.mapper import LivreurMapper
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import LivreurCreate, LivreurUpdate
from app.modules.livreurs.service import LivreurService


class LivreurServiceImpl(LivreurService):

    def __init__(
        self,
        repository: LivreurRepository,
        colis: ColisReferenceService,
        zones: ZoneService
    ):
        self.repository = repository
        self.colis = colis
        self.zones = zones

    def _get_livreur(self, livreur_id: int, lock: bool = False):
        livreur = self.repository.find_by_id(livreur_id, lock=lock)
        if livreur is None:
            raise LivreurNotFoundException()
        return livreur

    def find_by_id(self, livreur_id: int, lock: bool = False):
        livreur = self._get_livreur(livreur_id, lock=lock)
        return LivreurMapper.to_response(livreur)

    def a_des_colis_non_livres(self, livreur_id: int) -> bool:
        return self.colis.exists_non_livre_by_livreur(livreur_id)

    def find_all(
        self,
        offset: int = 0,
        limit: int = 10,
        id_zone: int | None = None,
        keyword: str | None = None
    ):
        items, total = self.repository.find_all(offset, limit, id_zone, keyword)
        return [LivreurMapper.to_response(item) for item in items], total

    def _save(self, livreur):
        self.repository.save(livreur)
        return LivreurMapper.to_response(livreur)

    def create(self, schema: LivreurCreate):
        with self.repository.db.begin():
            self.zones.find_by_id(schema.id_zone)
            livreur = LivreurMapper.to_model(schema)
            return self._save(livreur)

    def update(self, livreur_id: int, schema: LivreurUpdate):
        with self.repository.db.begin():
            livreur = self._get_livreur(livreur_id, lock=True)

            # Un livreur change de zone uniquement après ses livraisons.
            if schema.id_zone is not None and schema.id_zone != livreur.id_zone:
                self.zones.find_by_id(schema.id_zone)
                if self.a_des_colis_non_livres(livreur_id):
                    raise LivreurZoneChangeException()

            LivreurMapper.update_model(livreur, schema)
            return self._save(livreur)

    def delete(self, livreur_id: int):
        """Supprime le livreur seulement si aucun colis ne lui est lié."""
        with self.repository.db.begin():
            livreur = self._get_livreur(livreur_id, lock=True)
            if livreur.compte is not None:
                raise ConflictException("Supprimez d'abord le compte du livreur")
            if self.colis.exists_by_livreur(livreur_id):
                raise LivreurInUseException()
            self.repository.delete(livreur)
