from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.service import LivreurReferenceService


class LivreurReferenceServiceImpl(LivreurReferenceService):
    """Vérifie les liens sans charger les autres services métier."""

    def __init__(self, repository: LivreurRepository):
        self.repository = repository

    def exists_by_zone(self, zone_id: int) -> bool:
        return self.repository.exists_by_zone(zone_id)


def get_livreur_repository(db: Session = Depends(get_db)):
    return LivreurRepository(db)


def get_livreur_reference_service(
    repository: LivreurRepository = Depends(get_livreur_repository)
):
    return LivreurReferenceServiceImpl(repository)
