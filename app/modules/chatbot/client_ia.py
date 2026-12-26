import logging
from abc import ABC, abstractmethod

import httpx

from app.core import config
from app.core.exceptions import ServiceUnavailableException

logger = logging.getLogger(__name__)
URL_GROQ = "https://api.groq.com/openai/v1/chat/completions"


class ClientIA(ABC):
    @abstractmethod
    def envoyer(self, messages: list[dict[str, str]]) -> str:
        pass


def panne(raison: str) -> ServiceUnavailableException:
    # Ne jamais journaliser les en-têtes, les messages ou la réponse de Groq.
    logger.warning("Groq indisponible (%s)", raison)
    return ServiceUnavailableException("Chatbot temporairement indisponible")


class GroqClientIA(ClientIA):
    def envoyer(self, messages: list[dict[str, str]]) -> str:
        if not config.GROQ_API_KEY:
            raise panne("clé absente")

        try:
            response = httpx.post(
                URL_GROQ,
                headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
                json={"model": config.GROQ_MODEL, "messages": messages},
                timeout=config.GROQ_TIMEOUT_SECONDS
            )
            response.raise_for_status()
            texte = response.json()["choices"][0]["message"]["content"]
        except httpx.TimeoutException:
            raise panne("délai dépassé") from None
        except httpx.HTTPStatusError as exc:
            raise panne(f"HTTP {exc.response.status_code}") from None
        except httpx.HTTPError:
            raise panne("erreur de connexion") from None
        except (ValueError, KeyError, IndexError, TypeError):
            raise panne("réponse invalide") from None

        if not isinstance(texte, str) or not texte.strip():
            raise panne("réponse vide ou invalide")
        return texte.strip()


def get_client_ia() -> ClientIA:
    return GroqClientIA()
