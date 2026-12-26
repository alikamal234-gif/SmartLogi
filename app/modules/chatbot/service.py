import re
from pathlib import Path

from app.modules.chatbot.client_ia import ClientIA
from app.modules.chatbot.schemas import QuestionChatbot, ReponseChatbot
from app.modules.colis.schemas import SuiviResponse
from app.modules.colis.service import ColisService


def lire_prompt() -> str:
    fichier = Path(__file__).parent / "prompt_systeme.txt"
    return fichier.read_text(encoding="utf-8").strip()


def masquer_coordonnees(texte: str) -> str:
    """Masque les coordonnées courantes saisies dans les champs libres."""
    texte = re.sub(r"\S+@\S+", "[email]", texte)
    texte = re.sub(r"(?<!\w)\+?(?:\d[ .()-]?){8,14}\d\b", "[téléphone]", texte)
    texte = re.sub(r"(?i)\b\d+[ ,]+(?:rue|avenue|boulevard|bd)\b[^?;\n]*", "[adresse]", texte)
    return re.sub(r"(?i)\b(?:je m'appelle|mon nom est|mon adresse est)\s+[^,?.\n]+",
                  "[information masquée]", texte)


def construire_contexte(suivi: SuiviResponse) -> str:
    lignes = [
        f"Numéro de suivi : {suivi.numero_suivi}",
        f"Statut actuel : {suivi.statut.value}",
        f"Priorité : {suivi.priorite.value}",
        f"Ville de destination : {masquer_coordonnees(suivi.ville_destination)}",
        f"Création : {suivi.date_creation.isoformat()}",
        "Étapes du colis"
    ]
    for etape in suivi.etapes:
        lignes.append(f"{etape.date_changement.isoformat()} - {etape.statut.value}")
    return "\n".join(lignes)


class ChatbotService:
    def __init__(self, client_ia: ClientIA, colis: ColisService):
        self.client_ia = client_ia
        self.colis = colis

    def repondre(self, demande: QuestionChatbot) -> ReponseChatbot:
        messages = [{"role": "system", "content": lire_prompt()}]
        if demande.numero_suivi:
            suivi = self.colis.suivre(demande.numero_suivi)
            messages.append({"role": "system", "content": construire_contexte(suivi)})

        messages.append({"role": "user", "content": masquer_coordonnees(demande.question)})
        return ReponseChatbot(reponse=self.client_ia.envoyer(messages))
