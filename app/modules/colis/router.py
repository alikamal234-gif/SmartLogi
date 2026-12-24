from typing import Literal

from fastapi import APIRouter, Depends, UploadFile

from app.core.config import MAX_PROOF_SIZE
from app.core.pagination import Page, PaginationParams, paginate
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.enums import Statut, Priorite
from app.modules.colis.schemas import (
    ColisAffectation,
    ColisCreate,
    ColisPrioriteUpdate,
    ColisResponse,
    ColisStatutUpdate,
    ColisUpdate,
    SuiviResponse
)
from app.modules.colis.service import ColisService


gestion_router = APIRouter(tags=["Colis - Gestion"])

client_router = APIRouter(tags=["Colis - Client"])

livreur_router = APIRouter(tags=["Colis - Livreur"])

suivi_router = APIRouter(tags=["Suivi public"])


@client_router.post(
    "/clients/{client_id}/colis",
    response_model=ColisResponse,
    status_code=201
)
def create_colis(
    client_id: int,
    schema: ColisCreate,
    service: ColisService = Depends(get_colis_service)
):
    """L'identifiant de l'expéditeur vient de l'URL."""
    return service.create(client_id, schema)


@gestion_router.get(
    "/colis",
    response_model=Page[ColisResponse]
)
def list_colis(
    statut: Statut | None = None,
    priorite: Priorite | None = None,
    id_zone: int | None = None,
    id_livreur: int | None = None,
    id_client_expediteur: int | None = None,
    ville: str | None = None,
    en_cours: bool | None = None,
    keyword: str | None = None,
    sort_by: Literal[
        "id", "date_creation", "ville_destination", "id_zone",
        "id_livreur", "priorite", "statut"
    ] = "id",
    order: Literal["asc", "desc"] = "asc",
    params: PaginationParams = Depends(),
    service: ColisService = Depends(get_colis_service)
):
    """Recherche par numéro de suivi, description ou ville de destination."""
    items, total = service.find_all(
        params.offset, params.size,
        statut=statut, priorite=priorite, id_zone=id_zone,
        id_livreur=id_livreur, id_client_expediteur=id_client_expediteur,
        ville_destination=ville, en_cours=en_cours, keyword=keyword,
        sort_by=sort_by, descending=order == "desc"
    )
    return paginate(items, total, params.page, params.size)


@client_router.get(
    "/clients/{client_id}/colis",
    response_model=Page[ColisResponse]
)
def list_client_colis(
    client_id: int,
    statut: Statut | None = None,
    priorite: Priorite | None = None,
    en_cours: bool | None = None,
    params: PaginationParams = Depends(),
    service: ColisService = Depends(get_colis_service)
):
    """Avec en_cours=false, seuls les colis livrés sont retournés."""
    items, total = service.find_by_client(
        client_id, params.offset, params.size, statut, priorite, en_cours
    )
    return paginate(items, total, params.page, params.size)


@livreur_router.get(
    "/livreurs/{livreur_id}/colis",
    response_model=Page[ColisResponse]
)
def list_livreur_colis(
    livreur_id: int,
    statut: Statut | None = None,
    priorite: Priorite | None = None,
    id_zone: int | None = None,
    ville: str | None = None,
    params: PaginationParams = Depends(),
    service: ColisService = Depends(get_colis_service)
):
    items, total = service.find_by_livreur(
        livreur_id, params.offset, params.size, statut, priorite, id_zone, ville
    )
    return paginate(items, total, params.page, params.size)


@gestion_router.get(
    "/colis/{colis_id}",
    response_model=ColisResponse
)
def get_colis(colis_id: int, service: ColisService = Depends(get_colis_service)):
    return service.find_by_id(colis_id)


@gestion_router.patch(
    "/colis/{colis_id}",
    response_model=ColisResponse
)
def update_colis(
    colis_id: int,
    schema: ColisUpdate,
    service: ColisService = Depends(get_colis_service)
):
    return service.update(colis_id, schema)


@gestion_router.delete(
    "/colis/{colis_id}",
    status_code=204
)
def delete_colis(colis_id: int, service: ColisService = Depends(get_colis_service)):
    service.delete(colis_id)


@gestion_router.put(
    "/colis/{colis_id}/affectation",
    response_model=ColisResponse
)
def assign_livreur(
    colis_id: int,
    schema: ColisAffectation,
    service: ColisService = Depends(get_colis_service)
):
    return service.assign_livreur(colis_id, schema)


@gestion_router.patch(
    "/colis/{colis_id}/priorite",
    response_model=ColisResponse
)
def update_priorite(
    colis_id: int,
    schema: ColisPrioriteUpdate,
    service: ColisService = Depends(get_colis_service)
):
    return service.update_priorite(colis_id, schema)


@livreur_router.patch(
    "/livreurs/{livreur_id}/colis/{colis_id}/statut",
    response_model=ColisResponse
)
def update_statut(
    livreur_id: int,
    colis_id: int,
    schema: ColisStatutUpdate,
    service: ColisService = Depends(get_colis_service)
):
    return service.update_statut(livreur_id, colis_id, schema)


@livreur_router.put(
    "/livreurs/{livreur_id}/colis/{colis_id}/preuve",
    response_model=ColisResponse
)
def upload_proof(
    livreur_id: int,
    colis_id: int,
    file: UploadFile,
    service: ColisService = Depends(get_colis_service)
):
    """Dépose ou remplace une preuve JPEG, PNG ou PDF de 5 Mo maximum."""
    # Un octet de plus suffit pour détecter un dépassement.
    content = file.file.read(MAX_PROOF_SIZE + 1)
    return service.upload_proof(
        livreur_id, colis_id, file.filename or "", file.content_type, content
    )


@suivi_router.get(
    "/suivi/{numero_suivi}",
    response_model=SuiviResponse
)
def track_colis(
    numero_suivi: str,
    service: ColisService = Depends(get_colis_service)
):
    colis, events = service.track(numero_suivi)
    return SuiviResponse(
        numero_suivi=colis.numero_suivi, statut=colis.statut, etapes=events
    )
