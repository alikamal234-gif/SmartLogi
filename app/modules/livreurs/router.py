from fastapi import APIRouter, Depends

from app.core.pagination import Page, PaginationParams, paginate
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurUpdate,
    LivreurResponse
)
from app.modules.livreurs.service import LivreurService


router = APIRouter(prefix="/livreurs", tags=["Livreurs"])


@router.post("", response_model=LivreurResponse, status_code=201)
def create_livreur(
    schema: LivreurCreate,
    service: LivreurService = Depends(get_livreur_service)
):
    return service.create(schema)


@router.get("", response_model=Page[LivreurResponse])
def list_livreurs(
    id_zone: int | None = None,
    keyword: str | None = None,
    params: PaginationParams = Depends(),
    service: LivreurService = Depends(get_livreur_service)
):
    items, total = service.find_all(params.offset, params.size, id_zone, keyword)
    return paginate(items, total, params.page, params.size)


@router.get("/{livreur_id}", response_model=LivreurResponse)
def get_livreur(
    livreur_id: int,
    service: LivreurService = Depends(get_livreur_service)
):
    return service.find_by_id(livreur_id)


@router.patch("/{livreur_id}", response_model=LivreurResponse)
def update_livreur(
    livreur_id: int,
    schema: LivreurUpdate,
    service: LivreurService = Depends(get_livreur_service)
):
    return service.update(livreur_id, schema)


@router.delete("/{livreur_id}", status_code=204)
def delete_livreur(
    livreur_id: int,
    service: LivreurService = Depends(get_livreur_service)
):
    service.delete(livreur_id)
