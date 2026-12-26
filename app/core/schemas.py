from pydantic import BaseModel, model_validator


class ErrorDetail(BaseModel):
    code: int
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail


class PartialUpdate(BaseModel, extra="forbid"):

    @model_validator(mode="after")
    def check_fields(self):
        """Un PATCH peut omettre des champs, mais pas les vider avec null."""
        values = self.model_dump(exclude_unset=True)
        if not values or None in values.values():
            raise ValueError("Indiquez au moins un champ et aucune valeur nulle")
        return self
