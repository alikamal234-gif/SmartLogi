from fastapi import APIRouter, Depends

from app.modules.historique.dependencies import get_historique_service
from app.modules.historique.schemas import HistoriqueResponse
from app.modules.historique.service import HistoriqueService


router = APIRouter(tags=["Historique"])


@router.get("/colis/{colis_id}/historique", response_model=list[HistoriqueResponse])
def get_historique(
    colis_id: int,
    service: HistoriqueService = Depends(get_historique_service)
):
    return service.find_by_colis(colis_id)
