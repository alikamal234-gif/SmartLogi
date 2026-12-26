from sqlalchemy.exc import IntegrityError

from app.core.database import is_unique_violation
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.expediteurs.service import ClientExpediteurService
from app.modules.livreurs.service import LivreurService
from app.modules.utilisateurs.exceptions import (
    CompteAlreadyExistsException,
    EmailAlreadyExistsException,
    IdentifiantsInvalidesException,
    LivreurCompteDeleteNotAllowedException,
    SelfDeleteNotAllowedException,
    UtilisateurNotFoundException
)
from app.modules.utilisateurs.mapper import to_response
from app.modules.utilisateurs.model import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.shemas import TokenResponse, UtilisateurCreate


class UtilisateurService:
    def __init__(
        self,
        repository: UtilisateurRepository,
        livreurs: LivreurService,
        clients: ClientExpediteurService
    ):
        self.repository = repository
        self.livreurs = livreurs
        self.clients = clients

    def login(self, email: str, password: str) -> TokenResponse:
        utilisateur = self.repository.get_by_email(email)
        if utilisateur is None or not verify_password(password, utilisateur.mot_de_passe_hash):
            raise IdentifiantsInvalidesException()

        token = create_access_token(utilisateur.id, utilisateur.role.value)
        return TokenResponse(access_token=token)

    def create(self, schema: UtilisateurCreate):
        if self.repository.get_by_email(schema.email):
            raise EmailAlreadyExistsException()

        if schema.id_livreur is not None:
            self.livreurs.find_by_id(schema.id_livreur)
            if self.repository.get_by_livreur(schema.id_livreur):
                raise CompteAlreadyExistsException()

        if schema.id_client_expediteur is not None:
            self.clients.find_by_id(schema.id_client_expediteur)
            if self.repository.get_by_client(schema.id_client_expediteur):
                raise CompteAlreadyExistsException()

        utilisateur = Utilisateur(
            email=schema.email,
            mot_de_passe_hash=hash_password(schema.mot_de_passe),
            role=schema.role,
            id_livreur=schema.id_livreur,
            id_client_expediteur=schema.id_client_expediteur
        )
        try:
            self.repository.add(utilisateur)
        except IntegrityError as exc:
            self.repository.db.rollback()
            # Deux requêtes peuvent avoir vérifié le même email ou la même fiche.
            if not is_unique_violation(exc):
                raise
            if self.repository.get_by_email(schema.email):
                raise EmailAlreadyExistsException() from exc
            raise CompteAlreadyExistsException() from exc
        return to_response(utilisateur)

    def find_all(self, offset: int, limit: int, role: RoleUtilisateur | None = None):
        items, total = self.repository.find_all(offset, limit, role)
        return [to_response(item) for item in items], total

    def _get_utilisateur(self, utilisateur_id: int) -> Utilisateur:
        utilisateur = self.repository.get_by_id(utilisateur_id)
        if utilisateur is None:
            raise UtilisateurNotFoundException()
        return utilisateur

    def find_by_id(self, utilisateur_id: int):
        return to_response(self._get_utilisateur(utilisateur_id))

    def delete(self, utilisateur_id: int, gestionnaire_id: int):
        utilisateur = self._get_utilisateur(utilisateur_id)
        if utilisateur.id == gestionnaire_id:
            raise SelfDeleteNotAllowedException()

        if utilisateur.role == RoleUtilisateur.LIVREUR:
            self.livreurs.find_by_id(utilisateur.id_livreur, lock=True)
            if self.livreurs.a_des_colis_non_livres(utilisateur.id_livreur):
                raise LivreurCompteDeleteNotAllowedException()

        self.repository.delete(utilisateur)
