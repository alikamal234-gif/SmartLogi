import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

# Les tests fonctionnent aussi sans fichier .env.
os.environ.setdefault("DATABASE_URL", "sqlite://")

from app.core import config
from app.core.database import Base, get_db
from app.main import app


@pytest.fixture
def connection():
    """Isole chaque test dans une transaction annulée à la fin."""
    url = os.getenv("TEST_DATABASE_URL", "sqlite://")
    options = {"check_same_thread": False} if url == "sqlite://" else {}
    engine = create_engine(url, connect_args=options)

    with engine.connect() as conn:
        if conn.dialect.name == "postgresql":
            schema = "test_" + uuid4().hex
            conn.exec_driver_sql(f"CREATE SCHEMA {schema}")
            conn.exec_driver_sql(f"SET LOCAL search_path TO {schema}")
        else:
            conn.exec_driver_sql("PRAGMA foreign_keys = ON")
            conn.exec_driver_sql("BEGIN")

        Base.metadata.create_all(conn)
        yield conn
        conn.rollback()

    engine.dispose()


@pytest.fixture
def api(connection, tmp_path, monkeypatch):
    def test_db():
        with Session(bind=connection, join_transaction_mode="create_savepoint") as db:
            yield db

    monkeypatch.setattr(config, "UPLOAD_DIR", tmp_path)
    app.dependency_overrides[get_db] = test_db
    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            yield client
    finally:
        app.dependency_overrides.clear()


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
def colis(api, references):
    response = api.post("/clients/1/colis", json=references)
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture
def en_transit(api, colis):
    response = api.put("/colis/1/affectation", json={"id_livreur": 1})
    assert response.status_code == 200, response.text
    for statut in ["COLLECTE", "EN_STOCK", "EN_TRANSIT"]:
        response = api.patch("/livreurs/1/colis/1/statut", json={"statut": statut})
        assert response.status_code == 200, response.text
    return response.json()
