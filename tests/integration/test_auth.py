import sys

import jwt
import pytest

from app.core import config
from app.core.security import decode_access_token
from app.main import app
from app.scripts import creer_gestionnaire
from tests.conftest import MOT_DE_PASSE


def test_premier_gestionnaire(client, connecter, monkeypatch, capsys):
    email = "Admin@example.com"
    monkeypatch.setattr(sys, "argv", ["creer_gestionnaire", "--email", email])
    monkeypatch.setattr(creer_gestionnaire, "getpass", lambda prompt: MOT_DE_PASSE)
    creer_gestionnaire.main()
    headers = connecter(email)
    compte = client.get("/auth/me", headers=headers).json()
    assert compte["role"] == "GESTIONNAIRE"
    assert compte["email"] == email.lower()
    assert client.get("/health", headers=headers).json() == {"database": "connected"}
    assert client.get("/", headers=headers).status_code == 200
    with pytest.raises(SystemExit):
        creer_gestionnaire.main()
    assert "déjà utilisé" in capsys.readouterr().err


def test_connexion(client, creer_compte):
    compte = creer_compte("admin@example.com")
    form = {"username": "Admin@EXAMPLE.COM", "password": MOT_DE_PASSE}

    response = client.post("/auth/login", data=form)

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    token = response.json()["access_token"]
    payload = decode_access_token(token)
    assert set(payload) == {"sub", "role", "iat", "exp"}
    assert payload["sub"] == str(compte.id)
    assert payload["role"] == "GESTIONNAIRE"
    assert payload["exp"] - payload["iat"] == 3600
    moi = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert moi.json()["email"] == compte.email
    assert "mot_de_passe" not in moi.text


def test_identifiants_invalides(client, creer_compte):
    admin = creer_compte("admin@example.com")
    for email, password in [(admin.email, "incorrect"), ("inconnu@example.com", MOT_DE_PASSE),
                            (admin.email, "é" * 40)]:
        response = client.post("/auth/login", data={"username": email, "password": password})
        assert response.status_code == 401
        assert response.json() == {"error": {"code": 401, "message": "Email ou mot de passe incorrect"}}


def test_routes_sans_jeton(client):
    assert client.get("/clients").status_code == 401
    publiques = set()
    for route, operations in app.openapi()["paths"].items():
        for methode, operation in operations.items():
            if not operation.get("security"):
                publiques.add((methode, route))
                continue
            response = client.request(methode, route)
            assert response.status_code == 401, (methode, route)
            assert response.json()["error"]["code"] == 401
    assert publiques == {
        ("post", "/auth/login"),
        ("get", "/suivi/{numero_suivi}"),
        ("post", "/chatbot/messages")
    }


def test_token_invalide_ou_expire(client, creer_compte):
    compte = creer_compte("admin@example.com")
    expire = jwt.encode({"sub": str(compte.id), "exp": 1}, config.JWT_SECRET_KEY, algorithm="HS256")
    for token in ["invalide", expire]:
        response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 401


def test_livreur_proprietaire(client, livreur):
    assert client.get("/livreurs/1/colis", headers=livreur).status_code == 200
    assert client.get("/livreurs/2/colis", headers=livreur).status_code == 403
    assert client.get("/clients", headers=livreur).status_code == 403
    assert client.get("/zones", headers=livreur).status_code == 403
    assert client.get("/clients/1/colis", headers=livreur).status_code == 403


def test_droits_client(client, expediteur):
    for url in ["/clients", "/utilisateurs", "/destinataires", "/colis", "/livreurs/1/colis"]:
        assert client.get(url, headers=expediteur).status_code == 403
    assert client.get("/clients/2/colis", headers=expediteur).status_code == 403
    for url in ["/clients/1/colis", "/zones", "/zones/1"]:
        assert client.get(url, headers=expediteur).status_code == 200
    data = {
        "nom": "Alaoui", "prenom": "Hamza", "telephone": "0600000000",
        "email": "hamza@example.com", "adresse": "Rabat"
    }
    assert client.post("/destinataires", headers=expediteur, json=data).status_code == 201
