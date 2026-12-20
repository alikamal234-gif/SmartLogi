from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.references import get_colis_reference_service
from app.modules.colis.service import ColisReferenceService
from app.modules.expediteurs.repository import ClientExpediteurRepository
from app.modules.expediteurs.service_impl import ClientExpediteurServiceImpl


def get_client_repository(db: Session = Depends(get_db)):
    return ClientExpediteurRepository(db)


def get_client_service(
    repository: ClientExpediteurRepository = Depends(get_client_repository),
    colis: ColisReferenceService = Depends(get_colis_reference_service)
):
    return ClientExpediteurServiceImpl(repository, colis)
