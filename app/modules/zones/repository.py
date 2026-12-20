from sqlalchemy.orm import Session

from app.modules.zones.models import Zone


class ZoneRepository:

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, zone_id: int, lock: bool = False):
        return self.db.get(Zone, zone_id, with_for_update=lock)

    def find_by_code_postal(self, code_postal: str):
        return self.db.query(Zone).filter(
            Zone.code_postal == code_postal
        ).first()

    def find_all(self, offset: int = 0, limit: int = 10):
        query = self.db.query(Zone)

        total = query.count()

        items = query.order_by(Zone.id) \
            .offset(offset) \
            .limit(limit) \
            .all()

        return items, total

    def save(self, zone: Zone):
        self.db.add(zone)
        self.db.flush()

        return zone

    def delete(self, zone: Zone):
        self.db.delete(zone)
        self.db.flush()
