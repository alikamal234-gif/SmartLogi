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
        client_id: int,
        numero_suivi: str
    ) -> Colis:

        return Colis(
            numero_suivi=numero_suivi,
            description=schema.description,
            poids=schema.poids,
            priorite=schema.priorite,
            ville_destination=schema.ville_destination,
            id_client_expediteur=client_id,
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

        # Ne touche qu'aux champs envoyés dans le PATCH.
        for field, value in schema.model_dump(exclude_unset=True).items():
            setattr(colis, field, value)

        return colis
