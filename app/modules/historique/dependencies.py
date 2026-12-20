from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.references import get_colis_reference_service
from app.modules.colis.service import ColisReferenceService
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.service_impl import HistoriqueServiceImpl


def get_historique_repository(db: Session = Depends(get_db)):
    return HistoriqueRepository(db)


def get_historique_service(
    repository: HistoriqueRepository = Depends(get_historique_repository),
    colis: ColisReferenceService = Depends(get_colis_reference_service)
):
    return HistoriqueServiceImpl(repository, colis)
