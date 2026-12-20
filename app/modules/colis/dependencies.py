from fastapi import Depends

from app.modules.colis.references import get_colis_repository
from app.modules.colis.repository import ColisRepository
from app.modules.colis.service_impl import ColisServiceImpl
from app.modules.destinataires.dependencies import get_destinataire_service
from app.modules.destinataires.service import DestinataireService
from app.modules.expediteurs.dependencies import get_client_service
from app.modules.expediteurs.service import ClientExpediteurService
from app.modules.historique.dependencies import get_historique_service
from app.modules.historique.service import HistoriqueService
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.service import LivreurService
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.service import ZoneService


def get_colis_service(
    repository: ColisRepository = Depends(get_colis_repository),
    clients: ClientExpediteurService = Depends(get_client_service),
    destinataires: DestinataireService = Depends(get_destinataire_service),
    zones: ZoneService = Depends(get_zone_service),
    livreurs: LivreurService = Depends(get_livreur_service),
    historique: HistoriqueService = Depends(get_historique_service)
):
    # FastAPI partage la même session entre ces services pendant la requête.
    return ColisServiceImpl(
        repository, clients, destinataires, zones, livreurs, historique
    )
