import httpx
import pytest

from app.core import config
from app.core.exceptions import ServiceUnavailableException
from app.modules.chatbot.client_ia import GroqClientIA, URL_GROQ
from app.modules.chatbot.service import construire_contexte
from app.modules.colis.schemas import SuiviResponse


def test_contexte_sans_donnees_personnelles():
    date = "2026-12-21T10:00:00+01:00"
    suivi = SuiviResponse(
        numero_suivi="SL-2026-000001", statut="EN_STOCK", priorite="HAUTE",
        ville_destination="Tanger", date_creation=date,
        etapes=[{"statut": "COLLECTE", "date_changement": date,
                 "commentaire": "Appeler le 0600000000"}],
        nom="Alami", adresse="10 rue du Port", email="aya@example.com"
    )

    texte = construire_contexte(suivi)

    for valeur in ["SL-2026-000001", "EN_STOCK", "HAUTE", "Tanger", "COLLECTE", date]:
        assert valeur in texte
    for valeur in ["Alami", "0600000000", "10 rue du Port", "aya@example.com"]:
        assert valeur not in texte


def test_requete_groq(monkeypatch):
    messages = [{"role": "user", "content": "Que veut dire EN_STOCK ?"}]

    def post(url, headers, json, timeout):
        assert url == URL_GROQ
        assert headers["Authorization"] == "Bearer " + config.GROQ_API_KEY
        assert json == {"model": config.GROQ_MODEL, "messages": messages}
        assert timeout == config.GROQ_TIMEOUT_SECONDS
        return httpx.Response(200, request=httpx.Request("POST", url),
                              json={"choices": [{"message": {"content": " En stock "}}]})

    monkeypatch.setattr(httpx, "post", post)
    assert GroqClientIA().envoyer(messages) == "En stock"


@pytest.mark.parametrize("panne, journal", [
    ("clé absente", "clé absente"),
    ("timeout", "délai dépassé"),
    ("connexion", "connexion"),
    (401, "HTTP 401"),
    (429, "HTTP 429"),
    (500, "HTTP 500"),
    ("format", "réponse invalide"),
    ("vide", "réponse vide"),
])
def test_pannes_groq(monkeypatch, caplog, panne, journal):
    def post(url, **kwargs):
        assert panne != "clé absente"
        if panne == "timeout":
            raise httpx.ReadTimeout(config.GROQ_API_KEY)
        if panne == "connexion":
            raise httpx.ConnectError(config.GROQ_API_KEY)
        code = panne if isinstance(panne, int) else 200
        contenu = {} if panne == "format" else {"choices": [{"message": {"content": " "}}]}
        return httpx.Response(code, request=httpx.Request("POST", url), json=contenu)

    cle = config.GROQ_API_KEY
    if panne == "clé absente":
        monkeypatch.setattr(config, "GROQ_API_KEY", "")
    monkeypatch.setattr(httpx, "post", post)

    with pytest.raises(ServiceUnavailableException) as erreur:
        GroqClientIA().envoyer([])

    assert erreur.value.status_code == 503
    assert journal in caplog.text
    assert cle not in caplog.text
