from fastapi import Depends

from app.modules.colis.references import get_colis_reference_service
from app.modules.colis.service import ColisReferenceService
from app.modules.livreurs.references import get_livreur_repository
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.service import ZoneService
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.service_impl import LivreurServiceImpl


def get_livreur_service(
    repository: LivreurRepository = Depends(get_livreur_repository),
    colis: ColisReferenceService = Depends(get_colis_reference_service),
    zones: ZoneService = Depends(get_zone_service)
):
    return LivreurServiceImpl(repository, colis, zones)
