def test_crud_zone(api):
    data = {"nom": "Tanger", "code_postal": "90000"}
    response = api.post("/zones", json=data)
    assert response.status_code == 201
    assert api.get("/zones/1").json() == {**data, "id": 1}
    assert api.post("/zones", json=data).status_code == 409
    assert api.post("/zones", json={**data, "code_postal": "abc"}).status_code == 422

    updated = api.patch("/zones/1", json={"nom": "Tanger centre"}).json()
    assert updated == {**data, "id": 1, "nom": "Tanger centre"}
    assert api.get("/zones").json()["items"] == [updated]
    assert api.delete("/zones/1").status_code == 204
    assert api.get("/zones/1").status_code == 404


def test_recherche_et_modification(api, references):
    assert api.get("/clients?keyword=ALA").json()["total"] == 1
    assert api.get("/livreurs?keyword=amine&id_zone=1").json()["total"] == 1
    assert api.get("/livreurs?keyword=amine&id_zone=2").json()["total"] == 0
    assert api.get("/livreurs?page=2&size=2").json()["items"][0]["id"] == 3
    assert api.get("/livreurs?size=101").status_code == 422

    contact = api.get("/clients/1").json()
    contact.pop("id")
    assert api.post("/clients", json=contact).status_code == 409
    contact["email"] = "autre@example.com"
    assert api.post("/clients", json=contact).status_code == 201
    assert api.patch("/clients/1", json={"email": contact["email"]}).status_code == 409
    assert api.patch("/clients/1", json={"adresse": "Fès"}).json()["adresse"] == "Fès"
    assert api.patch("/destinataires/1", json={"nom": "Bali"}).json()["nom"] == "Bali"
    assert api.patch("/livreurs/1", json={"id_zone": 99}).status_code == 404
    assert api.patch("/zones/2", json={"code_postal": "90000"}).status_code == 409

    assert api.delete("/zones/2").status_code == 409
    for url in ["/livreurs/3", "/zones/2", "/clients/1", "/destinataires/1"]:
        assert api.delete(url).status_code == 204
        assert api.get(url).status_code == 404


def test_references_protegees(api, colis):
    assert api.put("/colis/1/affectation", json={"id_livreur": 1}).status_code == 200
    for url in ["/livreurs/1", "/zones/1", "/clients/1", "/destinataires/1"]:
        assert api.delete(url).status_code == 409

    assert api.patch("/livreurs/1", json={"id_zone": 2}).status_code == 409
    assert api.patch("/livreurs/1", json={"vehicule": "Fourgon"}).status_code == 200
    assert api.delete("/colis/1").status_code == 204
    assert api.patch("/livreurs/1", json={"id_zone": 2}).status_code == 200
