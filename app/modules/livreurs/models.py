from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class Livreur(Base):

    __tablename__ = "livreurs"

    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    telephone = Column(String(20), nullable=False)
    vehicule = Column(String(100), nullable=False)

    id_zone = Column(
        Integer,
        ForeignKey("zones.id", ondelete="RESTRICT"),
        nullable=False
    )

    zone = relationship(
        "Zone",
        back_populates="livreurs"
    )

    compte = relationship("Utilisateur", uselist=False, passive_deletes="all")

    colis = relationship(
        "Colis",
        back_populates="livreur",
        passive_deletes="all"
    )
