from fastapi import APIRouter, Depends

from app.core.pagination import Page, PaginationParams, paginate
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)
from app.modules.zones.service import ZoneService


router = APIRouter(prefix="/zones", tags=["Zones"])


@router.post("", response_model=ZoneResponse, status_code=201)
def create_zone(
    schema: ZoneCreate,
    service: ZoneService = Depends(get_zone_service)
):
    return service.create(schema)


@router.get("", response_model=Page[ZoneResponse])
def list_zones(
    params: PaginationParams = Depends(),
    service: ZoneService = Depends(get_zone_service)
):
    items, total = service.find_all(params.offset, params.size)
    return paginate(items, total, params.page, params.size)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service)
):
    return service.find_by_id(zone_id)


@router.patch("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_id: int,
    schema: ZoneUpdate,
    service: ZoneService = Depends(get_zone_service)
):
    return service.update(zone_id, schema)


@router.delete("/{zone_id}", status_code=204)
def delete_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service)
):
    service.delete(zone_id)
