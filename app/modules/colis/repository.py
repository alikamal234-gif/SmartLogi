from sqlalchemy import or_, case
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.modules.colis.enums import Statut, Priorite


class ColisRepository:

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, colis_id: int, lock: bool = False):
        return self.db.get(Colis, colis_id, with_for_update=lock)

    def find_by_numero_suivi(self, numero_suivi: str):
        return self.db.query(Colis).filter(
            Colis.numero_suivi == numero_suivi
        ).first()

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
        query = self.db.query(Colis)

        # Filtrage

        if statut is not None:
            query = query.filter(Colis.statut == statut)

        if priorite is not None:
            query = query.filter(Colis.priorite == priorite)

        if id_zone is not None:
            query = query.filter(Colis.id_zone == id_zone)

        if id_livreur is not None:
            query = query.filter(
                Colis.id_livreur == id_livreur
            )

        if id_client_expediteur is not None:
            query = query.filter(
                Colis.id_client_expediteur == id_client_expediteur
            )

        if ville_destination:
            query = query.filter(
                Colis.ville_destination.ilike(ville_destination)
            )

        if en_cours is True:
            query = query.filter(Colis.statut != Statut.LIVRE)

        elif en_cours is False:
            query = query.filter(Colis.statut == Statut.LIVRE)

        # Recherche

        if keyword:
            query = query.filter(
                or_(
                    Colis.numero_suivi.ilike(f"%{keyword}%"),
                    Colis.description.ilike(f"%{keyword}%"),
                    Colis.ville_destination.ilike(f"%{keyword}%")
                )
            )

        total = query.count()

        # Tri

        sort_columns = {
            "id": Colis.id,
            "date_creation": Colis.date_creation,
            "ville_destination": Colis.ville_destination,
            "id_zone": Colis.id_zone,
            "id_livreur": Colis.id_livreur,

            "priorite": case(
                (Colis.priorite == Priorite.BASSE, 1),
                (Colis.priorite == Priorite.NORMALE, 2),
                (Colis.priorite == Priorite.HAUTE, 3),
                else_=0
            ),

            "statut": case(
                (Colis.statut == Statut.CREE, 1),
                (Colis.statut == Statut.COLLECTE, 2),
                (Colis.statut == Statut.EN_STOCK, 3),
                (Colis.statut == Statut.EN_TRANSIT, 4),
                (Colis.statut == Statut.LIVRE, 5),
                else_=0
            )
        }

        column = sort_columns.get(sort_by, Colis.id)

        if descending:
            query = query.order_by(column.desc(), Colis.id)
        else:
            query = query.order_by(column.asc(), Colis.id)

        # Pagination

        items = query.offset(offset).limit(limit).all()

        return items, total

    def exists_by_zone(self, zone_id: int):
        return self.db.query(Colis.id).filter(
            Colis.id_zone == zone_id
        ).first() is not None

    def exists_by_livreur(self, livreur_id: int):
        return self.db.query(Colis.id).filter(
            Colis.id_livreur == livreur_id
        ).first() is not None

    def exists_by_client(self, client_id: int):
        return self.db.query(Colis.id).filter(
            Colis.id_client_expediteur == client_id
        ).first() is not None

    def exists_by_destinataire(self, destinataire_id: int):
        return self.db.query(Colis.id).filter(
            Colis.id_destinataire == destinataire_id
        ).first() is not None

    def exists_non_livre_by_livreur(self, livreur_id: int):
        return self.db.query(Colis.id).filter(
            Colis.id_livreur == livreur_id,
            Colis.statut != Statut.LIVRE
        ).first() is not None

    def save(self, colis: Colis):
        self.db.add(colis)
        self.db.flush()

        return colis

    def delete(self, colis: Colis):
        self.db.delete(colis)
        self.db.flush()
