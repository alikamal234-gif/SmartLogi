from sqlalchemy.orm import Session

from app.modules.utilisateurs.model import RoleUtilisateur, Utilisateur


class UtilisateurRepository:

    def __init__(self, db: Session):
        self.db = db

    def add(self, utilisateur: Utilisateur) -> Utilisateur:

        utilisateur.email = utilisateur.email.strip().lower()

        self.db.add(utilisateur)
        self.db.commit()
        self.db.refresh(utilisateur)

        return utilisateur

    def get_by_id(self, utilisateur_id: int) -> Utilisateur | None:

        return self.db.query(Utilisateur).filter(
            Utilisateur.id == utilisateur_id
        ).first()

    def get_by_email(self, email: str) -> Utilisateur | None:

        return self.db.query(Utilisateur).filter(
            Utilisateur.email == email.strip().lower()
        ).first()

    def get_by_livreur(self, livreur_id: int) -> Utilisateur | None:

        return self.db.query(Utilisateur).filter(
            Utilisateur.id_livreur == livreur_id
        ).first()

    def get_by_client(self, client_id: int) -> Utilisateur | None:

        return self.db.query(Utilisateur).filter(
            Utilisateur.id_client_expediteur == client_id
        ).first()

    def find_all(self, offset: int = 0, limit: int = 10, role: RoleUtilisateur | None = None):

        query = self.db.query(Utilisateur)
        if role is not None:
            query = query.filter(Utilisateur.role == role)

        total = query.count()

        items = query.order_by(Utilisateur.id).offset(
            offset
        ).limit(limit).all()

        return items, total

    def delete(self, utilisateur: Utilisateur):

        self.db.delete(utilisateur)
        self.db.commit()
