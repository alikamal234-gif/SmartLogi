from sqlalchemy.orm import Session

from app.modules.destinataires.models import Destinataire


class DestinataireRepository:

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, destinataire_id: int, lock: bool = False):
        return self.db.get(Destinataire, destinataire_id, with_for_update=lock)

    def find_all(self, offset: int = 0, limit: int = 10):
        query = self.db.query(Destinataire)

        total = query.count()

        items = query.order_by(Destinataire.id) \
            .offset(offset) \
            .limit(limit) \
            .all()

        return items, total

    def save(self, destinataire: Destinataire):
        self.db.add(destinataire)
        self.db.flush()

        return destinataire

    def delete(self, destinataire: Destinataire):
        self.db.delete(destinataire)
        self.db.flush()
