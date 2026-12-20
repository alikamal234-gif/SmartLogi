from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.modules.expediteurs.models import ClientExpediteur


class ClientExpediteurRepository:

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, client_id: int, lock: bool = False):
        return self.db.get(ClientExpediteur, client_id, with_for_update=lock)

    def find_by_email(self, email: str):
        return self.db.query(ClientExpediteur).filter(
            ClientExpediteur.email == email
        ).first()

    def find_all(
        self,
        offset: int = 0,
        limit: int = 10,
        keyword: str | None = None
    ):
        query = self.db.query(ClientExpediteur)

        if keyword:
            query = query.filter(
                or_(
                    ClientExpediteur.nom.ilike(f"%{keyword}%"),
                    ClientExpediteur.prenom.ilike(f"%{keyword}%"),
                    ClientExpediteur.email.ilike(f"%{keyword}%"),
                    ClientExpediteur.telephone.ilike(f"%{keyword}%")
                )
            )

        total = query.count()

        items = query.order_by(ClientExpediteur.id) \
            .offset(offset) \
            .limit(limit) \
            .all()

        return items, total

    def save(self, client: ClientExpediteur):
        self.db.add(client)
        self.db.flush()

        return client

    def delete(self, client: ClientExpediteur):
        self.db.delete(client)
        self.db.flush()
