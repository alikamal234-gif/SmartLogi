from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class Destinataire(Base):

    __tablename__ = "destinataires"

    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False)
    telephone = Column(String(20), nullable=False)
    adresse = Column(String(255), nullable=False)

    colis = relationship(
        "Colis",
        back_populates="destinataire",
        passive_deletes="all"
    )