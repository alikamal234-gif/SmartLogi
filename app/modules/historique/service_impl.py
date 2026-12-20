from app.modules.colis.enums import Statut
from app.modules.colis.service import ColisReferenceService
from app.modules.historique.exceptions import HistoriqueNotFoundException
from app.modules.historique.mapper import HistoriqueMapper
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.service import HistoriqueService


class HistoriqueServiceImpl(HistoriqueService):

    def __init__(
        self,
        repository: HistoriqueRepository,
        colis: ColisReferenceService
    ):
        self.repository = repository
        self.colis = colis

    def find_by_colis(self, colis_id: int):
        """Retourne les événements du plus ancien au plus récent."""
        if not self.colis.exists_by_id(colis_id):
            raise HistoriqueNotFoundException()

        items = self.repository.find_by_colis(colis_id)
        return [HistoriqueMapper.to_response(item) for item in items]

    def create(self, id_colis: int, statut: Statut, commentaire: str | None = None):
        # Le service colis valide la transaction pour les deux opérations.
        event = HistoriqueMapper.to_model(id_colis, statut, commentaire)
        self.repository.save(event)
        return HistoriqueMapper.to_response(event)
