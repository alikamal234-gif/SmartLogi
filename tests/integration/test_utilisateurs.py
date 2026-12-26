from tests.conftest import MOT_DE_PASSE


def test_gestion_des_comptes(api, references, client, connecter):
    data = {
        "email": "Aya@Example.com", "mot_de_passe": MOT_DE_PASSE,
        "role": "CLIENT", "id_client_expediteur": 1
    }
    response = api.post("/utilisateurs", json=data)
    assert response.status_code == 201
    compte = response.json()
    assert compte["email"] == "aya@example.com"
    assert "mot_de_passe" not in response.text

    url = f"/utilisateurs/{compte['id']}"
    assert api.get(url).json() == compte
    assert api.get("/utilisateurs?role=CLIENT&size=1").json()["items"] == [compte]
    assert api.get("/utilisateurs?role=LIVREUR").json()["total"] == 0
    assert api.get("/utilisateurs?page=2&size=1").json()["items"] == [compte]
    assert api.post("/utilisateurs", json={**data, "email": compte["email"]}).status_code == 409
    assert api.post("/utilisateurs", json={**data, "email": "bis@example.com"}).status_code == 409
    assert api.delete("/clients/1").status_code == 409

    headers = connecter(compte["email"])
    assert client.get("/auth/me", headers=headers).json() == compte
    assert api.delete(url).status_code == 204
    assert client.get("/auth/me", headers=headers).status_code == 401
    assert api.get(url).status_code == 404
    assert api.delete(url).status_code == 404
    assert api.get("/clients/1").status_code == 200
    assert api.delete("/clients/1").status_code == 204


def test_creation_invalide_et_auto_suppression(api):
    base = {"email": "test@example.com", "mot_de_passe": MOT_DE_PASSE, "role": "CLIENT"}
    for champs in [
        {}, {"role": "LIVREUR"}, {"role": "GESTIONNAIRE", "id_livreur": 1},
        {"id_livreur": 1, "id_client_expediteur": 1},
        {"id_client_expediteur": 1, "mot_de_passe": "court"},
        {"id_client_expediteur": 1, "mot_de_passe": "é" * 37}
    ]:
        assert api.post("/utilisateurs", json={**base, **champs}).status_code == 422
    assert api.post("/utilisateurs", json={**base, "id_client_expediteur": 99}).status_code == 404
    livreur = {**base, "role": "LIVREUR", "id_livreur": 99}
    assert api.post("/utilisateurs", json=livreur).status_code == 404
    assert api.delete("/utilisateurs/1").status_code == 409


def test_suppression_compte_livreur(api, colis):
    data = {
        "email": "amine@example.com", "mot_de_passe": MOT_DE_PASSE,
        "role": "LIVREUR", "id_livreur": 1
    }
    compte = api.post("/utilisateurs", json=data).json()
    url = f"/utilisateurs/{compte['id']}"
    assert api.post("/utilisateurs", json={**data, "email": "bis@example.com"}).status_code == 409
    assert api.delete("/livreurs/1").status_code == 409
    assert api.put("/colis/1/affectation", json={"id_livreur": 1}).status_code == 200
    assert api.delete(url).status_code == 409
    assert api.put("/colis/1/affectation", json={"id_livreur": 2}).status_code == 200
    assert api.delete(url).status_code == 204
    assert api.get("/livreurs/1").status_code == 200
