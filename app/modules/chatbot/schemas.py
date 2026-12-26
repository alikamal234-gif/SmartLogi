from pydantic import BaseModel, ConfigDict, Field


class QuestionChatbot(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    question: str = Field(min_length=2, max_length=500)
    numero_suivi: str | None = Field(default=None, min_length=1, max_length=50)


class ReponseChatbot(BaseModel):
    reponse: str
