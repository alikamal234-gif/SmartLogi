import os

import pytest
from alembic import command
from alembic.config import Config
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy.engine import make_url

# Configurer la base avant d'importer l'application et son moteur SQLAlchemy.
load_dotenv()
url = make_url(os.getenv("DATABASE_URL", "postgresql+psycopg://localhost/smartlogi_db"))
os.environ["DATABASE_URL"] = url.set(database="smartlogi_test").render_as_string(hide_password=False)
os.environ["JWT_SECRET_KEY"] = "cle-factice-reservee-aux-tests-smartlogi"
os.environ["JWT_EXPIRE_MINUTES"] = "60"
os.environ["GROQ_API_KEY"] = "cle-groq-factice"

from app.core import config
from app.core.database import Base, SessionLocal, engine
from app.core.exceptions import ServiceUnavailableException
from app.core.security import hash_password
from app.main import app
from app.modules.chatbot.client_ia import ClientIA, get_client_ia
from app.modules.utilisateurs.model import Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository

MOT_DE_PASSE = "mot-de-passe-de-test"


class FauxClientIA(ClientIA):
    def __init__(self):
        self.messages = []
        self.en_panne = False

    def envoyer(self, messages):
        self.messages = messages
        if self.en_panne:
            raise ServiceUnavailableException("Chatbot temporairement indisponible")
        return "Réponse de test SmartLogi"


@pytest.fixture(scope="session")
def base_test():
    with engine.connect() as conn:
        if conn.exec_driver_sql("SELECT current_database()").scalar() != "smartlogi_test":
            pytest.fail("Les tests doivent utiliser uniquement smartlogi_test")
    command.upgrade(Config("alembic.ini"), "head")
    yield
    engine.dispose()


@pytest.fixture
def connection(base_test):
    tables = ", ".join(Base.metadata.tables)
    with engine.connect() as conn:
        conn.exec_driver_sql(f"TRUNCATE {tables} RESTART IDENTITY CASCADE")
        conn.commit()
        yield conn


@pytest.fixture
def faux_ia():
    return FauxClientIA()


@pytest.fixture
def client(connection, tmp_path, monkeypatch, faux_ia):
    monkeypatch.setattr(config, "UPLOAD_DIR", tmp_path)
    monkeypatch.setitem(app.dependency_overrides, get_client_ia, lambda: faux_ia)
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


@pytest.fixture(scope="session")
def mot_de_passe_hash():
    return hash_password(MOT_DE_PASSE)


@pytest.fixture
def creer_compte(connection, mot_de_passe_hash):
    def creer(email, role="GESTIONNAIRE", **fiche):
        with SessionLocal() as db:
            compte = Utilisateur(
                email=email, role=role, mot_de_passe_hash=mot_de_passe_hash, **fiche
            )
            return UtilisateurRepository(db).add(compte)

    return creer


@pytest.fixture
def connecter(client):
    def connexion(email, password=MOT_DE_PASSE):
        response = client.post("/auth/login", data={"username": email, "password": password})
        assert response.status_code == 200, response.text
        return {"Authorization": "Bearer " + response.json()["access_token"]}

    return connexion


@pytest.fixture
def api(creer_compte, connecter):
    """Client du gestionnaire pour les opérations de la partie 1."""
    admin = creer_compte("admin@example.com")
    with TestClient(app, headers=connecter(admin.email), raise_server_exceptions=False) as api:
        yield api


@pytest.fixture
def references(api):
    """Prépare deux zones et trois livreurs, dont deux à Tanger."""
    def create(url, data):
        response = api.post(url, json=data)
        assert response.status_code == 201, response.text

    create("/zones", {"nom": "Tanger", "code_postal": "90000"})
    create("/zones", {"nom": "Rabat", "code_postal": "10000"})

    contact = {
        "nom": "Alami", "prenom": "Aya", "email": "aya@example.com",
        "telephone": "0600000000", "adresse": "Tanger"
    }
    create("/clients", contact)
    create("/destinataires", {**contact, "email": "omar@example.com", "prenom": "Omar"})

    for name, zone in [("Amine", 1), ("Kamal", 1), ("Malika", 2)]:
        create("/livreurs", {
            "nom": "Safi", "prenom": name, "telephone": "0612345678",
            "vehicule": "Moto", "id_zone": zone
        })

    return {
        "description": "Livres", "poids": "2.30", "ville_destination": "Tanger",
        "id_destinataire": 1, "id_zone": 1
    }


@pytest.fixture
def expediteur(references, creer_compte, connecter):
    compte = creer_compte("aya@example.com", "CLIENT", id_client_expediteur=1)
    return connecter(compte.email)


@pytest.fixture
def livreur(references, creer_compte, connecter):
    compte = creer_compte("amine@example.com", "LIVREUR", id_livreur=1)
    return connecter(compte.email)


@pytest.fixture
def livreur2(references, creer_compte, connecter):
    compte = creer_compte("kamal@example.com", "LIVREUR", id_livreur=2)
    return connecter(compte.email)


@pytest.fixture
def colis(client, references, expediteur):
    response = client.post("/clients/1/colis", json=references, headers=expediteur)
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture
def en_transit(api, colis, livreur):
    response = api.put("/colis/1/affectation", json={"id_livreur": 1})
    assert response.status_code == 200, response.text
    for statut in ["COLLECTE", "EN_STOCK", "EN_TRANSIT"]:
        response = api.patch("/livreurs/1/colis/1/statut", json={"statut": statut}, headers=livreur)
        assert response.status_code == 200, response.text
    return response.json()
