from sqlalchemy.orm import Session

from app.modules.historique.models import HistoriqueLivraison


class HistoriqueRepository:

    def __init__(self, db: Session):
        self.db = db

    def find_by_colis(self, colis_id: int):
        return self.db.query(HistoriqueLivraison).filter(
            HistoriqueLivraison.id_colis == colis_id
        ).order_by(
            HistoriqueLivraison.date_changement.asc(),
            HistoriqueLivraison.id.asc()
        ).all()

    def save(self, historique: HistoriqueLivraison):
        self.db.add(historique)
        self.db.flush()

        return historique