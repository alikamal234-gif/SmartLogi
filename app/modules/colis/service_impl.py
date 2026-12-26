from pathlib import Path
from uuid import uuid4

from app.core import config
from app.modules.colis.enums import Statut, Priorite
from app.modules.colis.exceptions import (
    ColisAlreadyDeliveredException,
    ColisAssignmentNotAllowedException,
    ColisDeleteNotAllowedException,
    ColisNotFoundException,
    ColisUpdateNotAllowedException,
    InvalidStatusTransitionException,
    LivreurNotAssignedException,
    LivreurZoneMismatchException,
    ProofRequiredException,
    ProofUploadNotAllowedException
)
from app.modules.colis.mapper import ColisMapper
from app.modules.colis.proof import validate_proof, remove_proof
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisAffectation,
    ColisCreate,
    ColisPrioriteUpdate,
    ColisStatutUpdate,
    ColisUpdate,
    SuiviResponse
)
from app.modules.colis.service import ColisService
from app.modules.destinataires.service import DestinataireService
from app.modules.expediteurs.service import ClientExpediteurService
from app.modules.historique.service import HistoriqueService
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService


NEXT_STATUS = {
    Statut.CREE: Statut.COLLECTE,
    Statut.COLLECTE: Statut.EN_STOCK,
    Statut.EN_STOCK: Statut.EN_TRANSIT,
    Statut.EN_TRANSIT: Statut.LIVRE
}


class ColisServiceImpl(ColisService):

    def __init__(
        self,
        repository: ColisRepository,
        clients: ClientExpediteurService,
        destinataires: DestinataireService,
        zones: ZoneService,
        livreurs: LivreurService,
        historique: HistoriqueService
    ):
        self.repository = repository
        self.clients = clients
        self.destinataires = destinataires
        self.zones = zones
        self.livreurs = livreurs
        self.historique = historique

    def _get_colis(self, colis_id: int, lock: bool = False):
        colis = self.repository.find_by_id(colis_id, lock=lock)
        if colis is None:
            raise ColisNotFoundException()
        return colis

    def _get_assigned_colis(self, livreur_id: int, colis_id: int):
        colis = self._get_colis(colis_id, lock=True)
        if colis.id_livreur != livreur_id:
            raise LivreurNotAssignedException()
        return colis

    def find_by_id(self, colis_id: int):
        return ColisMapper.to_response(self._get_colis(colis_id))

    def find_all(
        self,
        offset: int = 0,
        limit: int = 10,
        statut: Statut | None = None,
        priorite: Priorite | None = None,
        id_zone: int | None = None,
        id_livreur: int | None = None,
        id_client_expediteur: int | None = None,
        ville_destination: str | None = None,
        en_cours: bool | None = None,
        keyword: str | None = None,
        sort_by: str = "id",
        descending: bool = False
    ):
        items, total = self.repository.find_all(
            offset, limit,
            statut=statut, priorite=priorite, id_zone=id_zone,
            id_livreur=id_livreur, id_client_expediteur=id_client_expediteur,
            ville_destination=ville_destination, en_cours=en_cours,
            keyword=keyword, sort_by=sort_by, descending=descending
        )
        return [ColisMapper.to_response(item) for item in items], total

    def find_by_client(
        self,
        client_id: int,
        offset: int = 0,
        limit: int = 10,
        statut: Statut | None = None,
        priorite: Priorite | None = None,
        en_cours: bool | None = None
    ):
        self.clients.find_by_id(client_id)
        return self.find_all(
            offset, limit, statut, priorite,
            id_client_expediteur=client_id, en_cours=en_cours
        )

    def find_by_livreur(
        self,
        livreur_id: int,
        offset: int = 0,
        limit: int = 10,
        statut: Statut | None = None,
        priorite: Priorite | None = None,
        id_zone: int | None = None,
        ville_destination: str | None = None
    ):
        self.livreurs.find_by_id(livreur_id)
        return self.find_all(
            offset, limit, statut, priorite, id_zone,
            id_livreur=livreur_id, ville_destination=ville_destination
        )

    def suivre(self, numero_suivi: str) -> SuiviResponse:
        colis = self.repository.find_by_numero_suivi(numero_suivi)
        if colis is None:
            raise ColisNotFoundException()

        return SuiviResponse(
            numero_suivi=colis.numero_suivi,
            statut=colis.statut,
            priorite=colis.priorite,
            ville_destination=colis.ville_destination,
            date_creation=colis.date_creation,
            etapes=self.historique.find_by_colis(colis.id)
        )

    def create(self, client_id: int, schema: ColisCreate):
        """Crée le colis et son premier événement dans la même transaction."""
        with self.repository.db.begin():
            self.clients.find_by_id(client_id)
            self.destinataires.find_by_id(schema.id_destinataire)
            self.zones.find_by_id(schema.id_zone)

            # Le numéro temporaire permet d'obtenir l'identifiant généré par la base.
            colis = ColisMapper.to_model(schema, client_id, uuid4().hex)
            self.repository.save(colis)
            colis.numero_suivi = f"SL-{colis.date_creation.year}-{colis.id:06d}"

            self.historique.create(colis.id, colis.statut, "Création du colis")
            return ColisMapper.to_response(colis)

    def update(self, colis_id: int, schema: ColisUpdate):
        """Corrige un colis avant collecte et retire le livreur si la zone change."""
        with self.repository.db.begin():
            colis = self._get_colis(colis_id, lock=True)
            if colis.statut != Statut.CREE:
                raise ColisUpdateNotAllowedException()

            if schema.id_destinataire is not None:
                self.destinataires.find_by_id(schema.id_destinataire)

            if schema.id_zone is not None and schema.id_zone != colis.id_zone:
                self.zones.find_by_id(schema.id_zone)
                if colis.id_livreur is not None:
                    message = f"Annulation de l'affectation du livreur #{colis.id_livreur}"
                    colis.id_livreur = None
                    self.historique.create(colis.id, colis.statut, message)

            ColisMapper.update_model(colis, schema)
            self.repository.save(colis)
            return ColisMapper.to_response(colis)

    def delete(self, colis_id: int):
        """La suppression en cascade retire aussi l'historique du colis."""
        with self.repository.db.begin():
            colis = self._get_colis(colis_id, lock=True)
            if colis.statut != Statut.CREE:
                raise ColisDeleteNotAllowedException()
            self.repository.delete(colis)

    def assign_livreur(self, colis_id: int, schema: ColisAffectation):
        """Affecte un livreur de la même zone avant le départ en transit."""
        with self.repository.db.begin():
            colis = self._get_colis(colis_id, lock=True)
            if colis.statut not in (Statut.CREE, Statut.COLLECTE, Statut.EN_STOCK):
                raise ColisAssignmentNotAllowedException()

            livreur = self.livreurs.find_by_id(schema.id_livreur, lock=True)
            if livreur.id_zone != colis.id_zone:
                raise LivreurZoneMismatchException()

            if colis.id_livreur == livreur.id:
                return ColisMapper.to_response(colis)

            message = f"Affectation au livreur #{livreur.id}"
            if colis.id_livreur is not None:
                message = f"Réaffectation du livreur #{colis.id_livreur} au livreur #{livreur.id}"

            colis.id_livreur = livreur.id
            self.repository.save(colis)
            self.historique.create(colis.id, colis.statut, message)
            return ColisMapper.to_response(colis)

    def update_statut(self, livreur_id: int, colis_id: int, schema: ColisStatutUpdate):
        """Autorise uniquement l'étape suivante du cycle de livraison."""
        with self.repository.db.begin():
            colis = self._get_assigned_colis(livreur_id, colis_id)
            if NEXT_STATUS.get(colis.statut) != schema.statut:
                raise InvalidStatusTransitionException(colis.statut.value, schema.statut.value)

            if schema.statut == Statut.LIVRE:
                proof = colis.chemin_preuve_livraison
                if not proof or not Path(proof).is_file():
                    raise ProofRequiredException()

            colis.statut = schema.statut
            self.repository.save(colis)
            self.historique.create(colis.id, colis.statut, schema.commentaire)
            return ColisMapper.to_response(colis)

    def update_priorite(self, colis_id: int, schema: ColisPrioriteUpdate):
        """La priorité reste modifiable jusqu'à la livraison."""
        with self.repository.db.begin():
            colis = self._get_colis(colis_id, lock=True)
            if colis.statut == Statut.LIVRE:
                raise ColisAlreadyDeliveredException()

            colis.priorite = schema.priorite
            self.repository.save(colis)
            return ColisMapper.to_response(colis)

    def upload_proof(
        self,
        livreur_id: int,
        colis_id: int,
        filename: str,
        content_type: str | None,
        content: bytes
    ):
        """Conserve l'ancienne preuve tant que la nouvelle n'est pas validée."""
        new_path = None
        try:
            with self.repository.db.begin():
                colis = self._get_assigned_colis(livreur_id, colis_id)
                if colis.statut != Statut.EN_TRANSIT:
                    raise ProofUploadNotAllowedException()

                extension = validate_proof(filename, content_type, content)
                old_path = colis.chemin_preuve_livraison
                config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
                new_path = config.UPLOAD_DIR / f"{uuid4().hex}{extension}"
                new_path.write_bytes(content)

                colis.chemin_preuve_livraison = new_path.as_posix()
                self.repository.save(colis)
                response = ColisMapper.to_response(colis)
        except Exception:
            if new_path is not None:
                remove_proof(new_path)
            raise

        if old_path:
            remove_proof(Path(old_path))
        return response
