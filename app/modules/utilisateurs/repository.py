from sqlalchemy.orm import Session

from app.modules.utilisateurs.model import Utilisateur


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