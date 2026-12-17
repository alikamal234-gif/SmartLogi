from app.modules.colis.models import Colis

from app.modules.colis.schemas import (
    ColisCreate,
    ColisUpdate,
    ColisResponse
)


class ColisMapper:

    @staticmethod
    def to_model(
        schema: ColisCreate,
        numero_suivi: str
    ) -> Colis:

        return Colis(
            numero_suivi=numero_suivi,
            description=schema.description,
            poids=schema.poids,
            priorite=schema.priorite,
            ville_destination=schema.ville_destination,
            id_client_expediteur=schema.id_client_expediteur,
            id_destinataire=schema.id_destinataire,
            id_zone=schema.id_zone
        )

    @staticmethod
    def to_response(colis: Colis) -> ColisResponse:

        return ColisResponse.model_validate(colis)

    @staticmethod
    def update_model(
        colis: Colis,
        schema: ColisUpdate
    ) -> Colis:

        colis.description = schema.description
        colis.poids = schema.poids
        colis.ville_destination = schema.ville_destination
        colis.id_destinataire = schema.id_destinataire
        colis.id_zone = schema.id_zone

        return colis