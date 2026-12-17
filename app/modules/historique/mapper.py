from app.modules.historique.models import HistoriqueLivraison
from app.modules.historique.schemas import HistoriqueResponse
from app.modules.colis.enums import Statut


class HistoriqueMapper:

    @staticmethod
    def to_model(
        id_colis: int,
        statut: Statut,
        commentaire: str | None = None
    ) -> HistoriqueLivraison:

        return HistoriqueLivraison(
            id_colis=id_colis,
            statut=statut,
            commentaire=commentaire
        )

    @staticmethod
    def to_response(
        historique: HistoriqueLivraison
    ) -> HistoriqueResponse:

        return HistoriqueResponse.model_validate(historique)