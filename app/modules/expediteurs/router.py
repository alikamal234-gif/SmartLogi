from fastapi import APIRouter, Depends

from app.core.pagination import Page, PaginationParams, paginate
from app.modules.expediteurs.dependencies import get_client_service
from app.modules.expediteurs.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
    ClientExpediteurResponse
)
from app.modules.expediteurs.service import ClientExpediteurService


router = APIRouter(prefix="/clients", tags=["Clients expéditeurs"])


@router.post("", response_model=ClientExpediteurResponse, status_code=201)
def create_client(
    schema: ClientExpediteurCreate,
    service: ClientExpediteurService = Depends(get_client_service)
):
    return service.create(schema)


@router.get("", response_model=Page[ClientExpediteurResponse])
def list_clients(
    keyword: str | None = None,
    params: PaginationParams = Depends(),
    service: ClientExpediteurService = Depends(get_client_service)
):
    items, total = service.find_all(params.offset, params.size, keyword)
    return paginate(items, total, params.page, params.size)


@router.get("/{client_id}", response_model=ClientExpediteurResponse)
def get_client(
    client_id: int,
    service: ClientExpediteurService = Depends(get_client_service)
):
    return service.find_by_id(client_id)


@router.patch("/{client_id}", response_model=ClientExpediteurResponse)
def update_client(
    client_id: int,
    schema: ClientExpediteurUpdate,
    service: ClientExpediteurService = Depends(get_client_service)
):
    return service.update(client_id, schema)


@router.delete("/{client_id}", status_code=204)
def delete_client(
    client_id: int,
    service: ClientExpediteurService = Depends(get_client_service)
):
    service.delete(client_id)
