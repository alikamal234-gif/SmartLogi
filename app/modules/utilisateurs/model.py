from enum import Enum

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Enum as SQLEnum,
    func
)

from app.core.database import Base


class RoleUtilisateur(str, Enum):

    GESTIONNAIRE = "GESTIONNAIRE"
    LIVREUR = "LIVREUR"
    CLIENT = "CLIENT"


class Utilisateur(Base):

    __tablename__ = "utilisateurs"

    id = Column(
        Integer,
        primary_key=True
    )

    email = Column(
        String,
        unique=True,
        nullable=False
    )

    mot_de_passe_hash = Column(
        String,
        nullable=False
    )

    role = Column(
        SQLEnum(
            RoleUtilisateur,
            name="role_utilisateur"
        ),
        nullable=False
    )

    date_creation = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    id_livreur = Column(
        Integer,
        ForeignKey("livreurs.id", ondelete="RESTRICT"),
        nullable=True,
        unique=True
    )

    id_client_expediteur = Column(
        Integer,
        ForeignKey(
            "client_expediteurs.id",
            ondelete="RESTRICT"
        ),
        nullable=True,
        unique=True
    )