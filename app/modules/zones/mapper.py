from app.modules.zones.models import Zone
from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)


class ZoneMapper:

    @staticmethod
    def to_model(schema: ZoneCreate) -> Zone:

        return Zone(
            nom=schema.nom,
            code_postal=schema.code_postal
        )

    @staticmethod
    def to_response(zone: Zone) -> ZoneResponse:

        return ZoneResponse.model_validate(zone)

    @staticmethod
    def update_model(zone: Zone, schema: ZoneUpdate) -> Zone:

        # Ne touche qu'aux champs envoyés dans le PATCH.
        for field, value in schema.model_dump(exclude_unset=True).items():
            setattr(zone, field, value)

        return zone
