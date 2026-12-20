from app.modules.livreurs.models import Livreur

from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurUpdate,
    LivreurResponse
)


class LivreurMapper:

    @staticmethod
    def to_model(schema: LivreurCreate) -> Livreur:

        return Livreur(
            nom=schema.nom,
            prenom=schema.prenom,
            telephone=schema.telephone,
            vehicule=schema.vehicule,
            id_zone=schema.id_zone
        )

    @staticmethod
    def to_response(livreur: Livreur) -> LivreurResponse:

        return LivreurResponse.model_validate(livreur)

    @staticmethod
    def update_model(
        livreur: Livreur,
        schema: LivreurUpdate
    ) -> Livreur:

        # Ne touche qu'aux champs envoyés dans le PATCH.
        for field, value in schema.model_dump(exclude_unset=True).items():
            setattr(livreur, field, value)

        return livreur
