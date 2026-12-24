from fastapi import APIRouter, Depends

from app.core.pagination import Page, PaginationParams, paginate
from app.modules.destinataires.dependencies import get_destinataire_service
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireUpdate,
    DestinataireResponse
)
from app.modules.destinataires.service import DestinataireService
from app.core.dependencies import (
    get_gestionnaire,
    get_gestionnaire_ou_client
)

router = APIRouter(prefix="/destinataires", tags=["Destinataires"])


@router.post(
    "",
    response_model=DestinataireResponse,
    status_code=201,
    dependencies=[Depends(get_gestionnaire_ou_client)]
)
def create_destinataire(
    schema: DestinataireCreate,
    service: DestinataireService = Depends(get_destinataire_service)
):
    return service.create(schema)


@router.get("", response_model=Page[DestinataireResponse] , dependencies=[Depends(get_gestionnaire)])
def list_destinataires(
    params: PaginationParams = Depends(),
    service: DestinataireService = Depends(get_destinataire_service)
):
    items, total = service.find_all(params.offset, params.size)
    return paginate(items, total, params.page, params.size)


@router.get("/{destinataire_id}", response_model=DestinataireResponse , dependencies=[Depends(get_gestionnaire)])
def get_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service)
):
    return service.find_by_id(destinataire_id)


@router.patch("/{destinataire_id}", response_model=DestinataireResponse , dependencies=[Depends(get_gestionnaire)])
def update_destinataire(
    destinataire_id: int,
    schema: DestinataireUpdate,
    service: DestinataireService = Depends(get_destinataire_service)
):
    return service.update(destinataire_id, schema)


@router.delete("/{destinataire_id}", status_code=204 , dependencies=[Depends(get_gestionnaire)])
def delete_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service)
):
    service.delete(destinataire_id)
