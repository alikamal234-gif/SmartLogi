import re

from sqlalchemy import text


def test_creation_et_suivi(api, colis):
    assert colis["id_livreur"] is None
    assert colis["statut"] == "CREE"
    assert colis["priorite"] == "NORMALE"
    assert colis["poids"] == "2.30"
    assert re.fullmatch(r"SL-\d{4}-\d{6}", colis["numero_suivi"])

    suivi = api.get("/tracking/" + colis["numero_suivi"]).json()
    assert suivi["statut"] == "CREE"
    assert len(suivi["historique"]) == 1
    assert "chemin_preuve_livraison" not in suivi
    assert api.get("/tracking/inconnu").status_code == 404

    for field in ["numero_suivi", "statut", "id_client_expediteur", "date_creation",
                  "id_livreur", "chemin_preuve_livraison"]:
        response = api.patch("/colis/1", json={"poids": 3, field: colis[field]})
        assert response.status_code == 422
    assert api.patch("/colis/1", json={"poids": None}).status_code == 422
    assert api.get("/colis/1").json() == colis


def test_creation_invalide(api, references):
    for poids in ["0", "-1", "0.001", "100000000.00"]:
        data = {**references, "poids": poids}
        assert api.post("/clients/1/colis", json=data).status_code == 422

    for field in ["id_destinataire", "id_zone"]:
        data = {**references, field: 99}
        assert api.post("/clients/1/colis", json=data).status_code == 404

    assert api.post("/clients/99/colis", json=references).status_code == 404
    assert api.get("/colis").json()["total"] == 0


def test_correction_partielle(api, colis):
    response = api.patch("/colis/1", json={"poids": 3})
    assert response.json() == {**colis, "poids": "3.00"}
    assert api.patch("/colis/1", json={}).status_code == 422
    assert api.patch("/colis/1", json={"id_destinataire": 99}).status_code == 404
    assert api.get("/colis/1").json() == response.json()


def test_affectation_et_changement_de_zone(api, colis, connection):
    url = "/colis/1/affectation"
    assert api.put(url, json={"id_livreur": 99}).status_code == 404
    assert api.put(url, json={"id_livreur": 3}).status_code == 422
    assert api.put(url, json={"id_livreur": 1}).status_code == 200
    assert api.put(url, json={"id_livreur": 2}).json()["id_livreur"] == 2
    assert api.patch("/colis/1", json={"id_zone": 1}).json()["id_livreur"] == 2
    assert api.patch("/colis/1", json={"id_zone": 99}).status_code == 404

    data = {"id_zone": 2, "ville_destination": "Rabat"}
    updated = api.patch("/colis/1", json=data).json()
    assert updated["id_livreur"] is None
    assert updated["description"] == colis["description"]
    events = api.get("/colis/1/historique").json()
    assert len(events) == 4
    assert all(event["statut"] == "CREE" for event in events)
    assert "#1" in events[1]["commentaire"]
    assert "Annulation" in events[-1]["commentaire"]
    assert "#2" in events[-1]["commentaire"]

    assert api.delete("/colis/1").status_code == 204
    assert api.get("/colis/1/historique").status_code == 404
    assert connection.scalar(text("SELECT count(*) FROM historique_livraison")) == 0


def test_transitions_et_reaffectation(api, colis):
    url = "/livreurs/1/colis/1/statut"
    assign = "/colis/1/affectation"
    assert api.patch(url, json={"statut": "COLLECTE"}).status_code == 403
    assert api.put(assign, json={"id_livreur": 1}).status_code == 200
    assert api.patch(url, json={"statut": "EN_STOCK"}).status_code == 409

    data = {"statut": "COLLECTE", "commentaire": "Pris en charge"}
    assert api.patch(url, json=data).status_code == 200
    assert api.patch(url, json={"statut": "CREE"}).status_code == 409
    assert api.patch("/colis/1", json={"poids": "3.50"}).status_code == 409
    assert api.delete("/colis/1").status_code == 409
    assert api.put(assign, json={"id_livreur": 2}).status_code == 200
    assert api.patch(url, json={"statut": "EN_STOCK"}).status_code == 403
    assert api.patch("/livreurs/2/colis/1/statut", json={"statut": "EN_STOCK"}).status_code == 200
    assert api.put(assign, json={"id_livreur": 1}).status_code == 200

    events = api.get("/colis/1/historique").json()
    assert len(events) == 6
    assert events[2]["commentaire"] == "Pris en charge"


def test_filtres_tri_et_pagination(api, references, colis):
    data = {**references, "priorite": "HAUTE", "description": "Romans"}
    second = api.post("/clients/1/colis", json=data).json()
    assert second["numero_suivi"] != colis["numero_suivi"]
    assert api.put("/colis/2/affectation", json={"id_livreur": 1}).status_code == 200
    page = api.get("/colis?sort_by=priorite&order=desc&size=1").json()
    assert page["items"][0]["id"] == 2
    assert page["total"] == page["total_pages"] == 2
    assert api.get("/colis?keyword=roma").json()["total"] == 1
    assert api.get("/colis?sort_by=inconnu").status_code == 422
    assert api.get("/colis?statut=CREE&id_zone=1&id_livreur=1&ville=tanger").json()["total"] == 1
    assert api.get("/livreurs/1/colis?priorite=HAUTE&ville=Tanger").json()["total"] == 1
    assert api.get("/livreurs/2/colis").json()["total"] == 0
    assert api.get("/clients/1/colis?en_cours=true").json()["total"] == 2
    assert api.get("/clients/99/colis").status_code == 404
