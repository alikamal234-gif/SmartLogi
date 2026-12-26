from app.modules.historique.repository import HistoriqueRepository


def test_rollback_si_historique_echoue(api, references, colis, monkeypatch, expediteur):
    """Simule une panne juste après l'écriture de l'événement."""
    save = HistoriqueRepository.save

    def fail(self, event):
        save(self, event)
        raise RuntimeError("Détail technique à masquer")

    monkeypatch.setattr(HistoriqueRepository, "save", fail)
    error = {"error": {"code": 500, "message": "Erreur interne du serveur"}}

    response = api.post("/clients/1/colis", headers=expediteur, json=references)
    assert response.status_code == 500
    assert response.json() == error
    assert api.get("/colis").json()["total"] == 1

    response = api.put("/colis/1/affectation", json={"id_livreur": 1})
    assert response.status_code == 500
    assert response.json() == error
    assert api.get("/colis/1").json()["id_livreur"] is None
    assert len(api.get("/colis/1/historique").json()) == 1
