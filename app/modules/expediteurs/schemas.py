from pydantic import BaseModel, Field, ConfigDict, EmailStr


class ClientExpediteurBase(BaseModel):

    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=255)
    telephone: str = Field(min_length=1, max_length=20)
    adresse: str = Field(min_length=1, max_length=255)


class ClientExpediteurCreate(ClientExpediteurBase):
    pass


class ClientExpediteurUpdate(ClientExpediteurBase):
    pass


class ClientExpediteurResponse(ClientExpediteurBase):

    id: int

    model_config = ConfigDict(from_attributes=True)