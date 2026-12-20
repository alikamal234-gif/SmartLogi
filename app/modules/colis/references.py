from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.repository import ColisRepository
from app.modules.colis.service import ColisReferenceService


class ColisReferenceServiceImpl(ColisReferenceService):
    """Vérifie les liens sans charger les autres services métier."""

    def __init__(self, repository: ColisRepository):
        self.repository = repository

    def exists_by_id(self, colis_id: int) -> bool:
        return self.repository.find_by_id(colis_id) is not None

    def exists_by_zone(self, zone_id: int) -> bool:
        return self.repository.exists_by_zone(zone_id)

    def exists_by_livreur(self, livreur_id: int) -> bool:
        return self.repository.exists_by_livreur(livreur_id)

    def exists_by_client(self, client_id: int) -> bool:
        return self.repository.exists_by_client(client_id)

    def exists_by_destinataire(self, destinataire_id: int) -> bool:
        return self.repository.exists_by_destinataire(destinataire_id)

    def exists_non_livre_by_livreur(self, livreur_id: int) -> bool:
        return self.repository.exists_non_livre_by_livreur(livreur_id)


def get_colis_repository(db: Session = Depends(get_db)):
    return ColisRepository(db)


def get_colis_reference_service(
    repository: ColisRepository = Depends(get_colis_repository)
):
    return ColisReferenceServiceImpl(repository)
