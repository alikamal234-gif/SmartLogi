from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_gestionnaire, get_utilisateur_connecte
from app.core.pagination import Page, PaginationParams, paginate
from app.modules.expediteurs.dependencies import get_client_service
from app.modules.expediteurs.service import ClientExpediteurService
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.service import LivreurService
from app.modules.utilisateurs.model import RoleUtilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.service import UtilisateurService
from app.modules.utilisateurs.shemas import TokenResponse, UtilisateurCreate, UtilisateurResponse

router = APIRouter(prefix="/auth", tags=["Authentification"])
utilisateur_router = APIRouter(prefix="/utilisateurs", tags=["Utilisateurs"])


def get_utilisateur_service(
    db: Session = Depends(get_db),
    livreurs: LivreurService = Depends(get_livreur_service),
    clients: ClientExpediteurService = Depends(get_client_service)
) -> UtilisateurService:
    return UtilisateurService(UtilisateurRepository(db), livreurs, clients)


@router.post("/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    service: UtilisateurService = Depends(get_utilisateur_service)
):
    """Utilisez votre email dans le champ username."""
    return service.login(form_data.username, form_data.password)


@router.get("/me", response_model=UtilisateurResponse)
def get_me(utilisateur: UtilisateurResponse = Depends(get_utilisateur_connecte)):
    return utilisateur


@utilisateur_router.post("", response_model=UtilisateurResponse, status_code=201)
def create_utilisateur(
    schema: UtilisateurCreate,
    service: UtilisateurService = Depends(get_utilisateur_service)
):
    return service.create(schema)


@utilisateur_router.get("", response_model=Page[UtilisateurResponse])
def list_utilisateurs(
    role: RoleUtilisateur | None = None,
    params: PaginationParams = Depends(),
    service: UtilisateurService = Depends(get_utilisateur_service)
):
    items, total = service.find_all(params.offset, params.size, role)
    return paginate(items, total, params.page, params.size)


@utilisateur_router.get("/{utilisateur_id}", response_model=UtilisateurResponse)
def get_utilisateur(
    utilisateur_id: int,
    service: UtilisateurService = Depends(get_utilisateur_service)
):
    return service.find_by_id(utilisateur_id)


@utilisateur_router.delete("/{utilisateur_id}", status_code=204)
def delete_utilisateur(
    utilisateur_id: int,
    gestionnaire: UtilisateurResponse = Depends(get_gestionnaire),
    service: UtilisateurService = Depends(get_utilisateur_service)
):
    service.delete(utilisateur_id, gestionnaire.id)
