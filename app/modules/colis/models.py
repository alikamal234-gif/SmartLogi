from sqlalchemy import (
    Column, Integer, String, Numeric,
    DateTime, ForeignKey, Enum, CheckConstraint
)

from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base
from app.modules.colis.enums import Statut, Priorite


class Colis(Base):

    __tablename__ = "colis"

    id = Column(Integer, primary_key=True)

    numero_suivi = Column(
        String(50),
        unique=True,
        nullable=False
    )

    description = Column(String(500), nullable=False)

    poids = Column(Numeric(10, 2), nullable=False)

    statut = Column(
        Enum(Statut, native_enum=False, create_constraint=True),
        default=Statut.CREE,
        nullable=False
    )

    priorite = Column(
        Enum(Priorite, native_enum=False, create_constraint=True),
        default=Priorite.NORMALE,
        nullable=False
    )

    ville_destination = Column(String(100), nullable=False)

    date_creation = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    chemin_preuve_livraison = Column(
        String(500),
        nullable=True
    )


    id_client_expediteur = Column(
        Integer,
        ForeignKey("client_expediteurs.id", ondelete="RESTRICT"),
        nullable=False
    )

    id_destinataire = Column(
        Integer,
        ForeignKey("destinataires.id", ondelete="RESTRICT"),
        nullable=False
    )

    id_zone = Column(
        Integer,
        ForeignKey("zones.id", ondelete="RESTRICT"),
        nullable=False
    )

    id_livreur = Column(
        Integer,
        ForeignKey("livreurs.id", ondelete="RESTRICT"),
        nullable=True
    )

    # Relationships

    client_expediteur = relationship(
        "ClientExpediteur",
        back_populates="colis"
    )

    destinataire = relationship(
        "Destinataire",
        back_populates="colis"
    )

    zone = relationship(
        "Zone",
        back_populates="colis"
    )

    livreur = relationship(
        "Livreur",
        back_populates="colis"
    )

    historiques = relationship(
        "HistoriqueLivraison",
        back_populates="colis",
        passive_deletes="all"
    )

    # Constraints

    __table_args__ = (
        CheckConstraint("poids > 0", name="check_poids_positif"),
    )