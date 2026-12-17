from sqlalchemy import (
    Column, Integer, String,
    DateTime, ForeignKey, Enum
)

from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base
from app.modules.colis.enums import Statut


class HistoriqueLivraison(Base):

    __tablename__ = "historique_livraison"

    id = Column(Integer, primary_key=True)

    id_colis = Column(
        Integer,
        ForeignKey("colis.id", ondelete="CASCADE"),
        nullable=False
    )

    statut = Column(
        Enum(Statut, native_enum=False, create_constraint=True),
        nullable=False
    )

    date_changement = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    commentaire = Column(String(500), nullable=True)

    colis = relationship(
        "Colis",
        back_populates="historiques"
    )