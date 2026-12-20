from pydantic import BaseModel, Field, ConfigDict, EmailStr

from app.core.schemas import PartialUpdate


class ClientExpediteurBase(BaseModel, extra="forbid"):

    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=255)
    telephone: str = Field(min_length=1, max_length=20)
    adresse: str = Field(min_length=1, max_length=255)


class ClientExpediteurCreate(ClientExpediteurBase):
    pass


class ClientExpediteurUpdate(PartialUpdate):

    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = Field(default=None, max_length=255)
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    adresse: str | None = Field(default=None, min_length=1, max_length=255)


class ClientExpediteurResponse(ClientExpediteurBase):

    id: int

    model_config = ConfigDict(from_attributes=True)
