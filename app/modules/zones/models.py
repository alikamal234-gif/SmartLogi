from app.core.database import Base

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class Zone(Base):

    __tablename__ = "zones"

    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False)
    code_postal = Column(String(5), unique=True, nullable=False)

    livreurs = relationship(
        "Livreur",
        back_populates="zone",
        passive_deletes="all"
    )

    colis = relationship(
        "Colis",
        back_populates="zone",
        passive_deletes="all"
    )