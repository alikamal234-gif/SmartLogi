from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.modules.livreurs.models import Livreur


class LivreurRepository:

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, livreur_id: int, lock: bool = False):
        return self.db.get(Livreur, livreur_id, with_for_update=lock)

    def find_all(
        self,
        offset: int = 0,
        limit: int = 10,
        id_zone: int | None = None,
        keyword: str | None = None
    ):
        query = self.db.query(Livreur)

        if id_zone is not None:
            query = query.filter(
                Livreur.id_zone == id_zone
            )

        if keyword:
            query = query.filter(
                or_(
                    Livreur.nom.ilike(f"%{keyword}%"),
                    Livreur.prenom.ilike(f"%{keyword}%"),
                    Livreur.telephone.ilike(f"%{keyword}%"),
                    Livreur.vehicule.ilike(f"%{keyword}%")
                )
            )

        total = query.count()

        items = query.order_by(Livreur.id) \
            .offset(offset) \
            .limit(limit) \
            .all()

        return items, total

    def exists_by_zone(self, zone_id: int):
        return self.db.query(Livreur.id).filter(
            Livreur.id_zone == zone_id
        ).first() is not None

    def save(self, livreur: Livreur):
        self.db.add(livreur)
        self.db.flush()

        return livreur

    def delete(self, livreur: Livreur):
        self.db.delete(livreur)
        self.db.flush()
