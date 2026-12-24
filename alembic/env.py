from alembic import context

from app.core.database import Base, engine

# Importation des models
from app.modules.zones.models import Zone
from app.modules.livreurs.models import Livreur
from app.modules.expediteurs.models import ClientExpediteur
from app.modules.destinataires.models import Destinataire
from app.modules.colis.models import Colis
from app.modules.historique.models import HistoriqueLivraison
from app.modules.utilisateurs.model import Utilisateur

target_metadata = Base.metadata


with engine.connect() as connection:

    context.configure(
        connection=connection,
        target_metadata=target_metadata
    )

    with context.begin_transaction():
        context.run_migrations()