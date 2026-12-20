from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.references import get_colis_reference_service
from app.modules.colis.service import ColisReferenceService
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.service_impl import DestinataireServiceImpl


def get_destinataire_repository(db: Session = Depends(get_db)):
    return DestinataireRepository(db)


def get_destinataire_service(
    repository: DestinataireRepository = Depends(get_destinataire_repository),
    colis: ColisReferenceService = Depends(get_colis_reference_service)
):
    return DestinataireServiceImpl(repository, colis)
