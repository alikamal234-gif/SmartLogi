from fastapi import APIRouter, Depends

from app.core.schemas import ErrorResponse
from app.modules.chatbot.client_ia import ClientIA, get_client_ia
from app.modules.chatbot.schemas import QuestionChatbot, ReponseChatbot
from app.modules.chatbot.service import ChatbotService
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.service import ColisService

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


@router.post("/messages", response_model=ReponseChatbot, responses={
    404: {"model": ErrorResponse, "description": "Colis introuvable"},
    503: {"model": ErrorResponse, "description": "Chatbot indisponible"}
})
def envoyer_message(
    demande: QuestionChatbot,
    client_ia: ClientIA = Depends(get_client_ia),
    colis: ColisService = Depends(get_colis_service)
):
    """Posez une question sans données personnelles. Le numéro de suivi est facultatif."""
    return ChatbotService(client_ia, colis).repondre(demande)
