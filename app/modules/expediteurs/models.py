from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class ClientExpediteur(Base):

    __tablename__ = "client_expediteurs"

    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    telephone = Column(String(20), nullable=False)
    adresse = Column(String(255), nullable=False)

    compte = relationship("Utilisateur", uselist=False, passive_deletes="all")

    colis = relationship(
        "Colis",
        back_populates="client_expediteur",
        passive_deletes="all"
    )
