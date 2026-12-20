from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.references import get_colis_reference_service
from app.modules.colis.service import ColisReferenceService
from app.modules.livreurs.references import get_livreur_reference_service
from app.modules.livreurs.service import LivreurReferenceService
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.service_impl import ZoneServiceImpl


def get_zone_repository(db: Session = Depends(get_db)):
    return ZoneRepository(db)


def get_zone_service(
    repository: ZoneRepository = Depends(get_zone_repository),
    colis: ColisReferenceService = Depends(get_colis_reference_service),
    livreurs: LivreurReferenceService = Depends(get_livreur_reference_service)
):
    return ZoneServiceImpl(repository, colis, livreurs)
