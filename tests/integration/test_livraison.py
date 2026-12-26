from io import BytesIO
from pathlib import Path

from PIL import Image
from pypdf import PdfWriter

from app.core.config import MAX_PROOF_SIZE
from app.modules.colis.repository import ColisRepository


PREUVE = "/livreurs/1/colis/1/preuve"
STATUT = "/livreurs/1/colis/1/statut"


def photo():
    stream = BytesIO()
    Image.new("RGB", (8, 8)).save(stream, "PNG")
    return {"file": ("photo.png", stream.getvalue(), "image/png")}


def test_depot_hors_transit(api, colis, livreur, livreur2):
    api.put("/colis/1/affectation", json={"id_livreur": 1})
    assert api.put(PREUVE, headers=livreur, files=photo()).status_code == 409
    assert api.put("/livreurs/2/colis/1/preuve", headers=livreur2, files=photo()).status_code == 403


def test_fichiers_invalides(api, en_transit, tmp_path, livreur):
    for file in [
        ("vide.jpg", b"", "image/jpeg"),
        ("faux.png", b"image", "image/png"),
        ("faux.pdf", b"%PDF-1.7\n", "application/pdf"),
        ("texte.txt", b"texte", "text/plain"),
        ("photo.png", b"A" * (MAX_PROOF_SIZE + 1), "image/png")
    ]:
        response = api.put(PREUVE, headers=livreur, files={"file": file})
        assert response.status_code == 422, response.text
    assert not list(tmp_path.iterdir())
    assert api.patch(STATUT, headers=livreur, json={"statut": "LIVRE"}).status_code == 422


def test_livraison_et_remplacement_preuve(api, client, en_transit, livreur, expediteur):
    assert api.put("/colis/1/affectation", json={"id_livreur": 2}).status_code == 409
    assert api.patch("/colis/1/priorite", json={"priorite": "HAUTE"}).status_code == 200
    assert api.patch(STATUT, headers=livreur, json={"statut": "LIVRE"}).status_code == 422

    first = api.put(PREUVE, headers=livreur, files=photo())
    assert first.status_code == 200, first.text
    old_path = Path(first.json()["chemin_preuve_livraison"])
    assert old_path.is_file()

    stream = BytesIO()
    pdf = PdfWriter()
    pdf.add_blank_page(width=100, height=100)
    pdf.write(stream)
    files = {"file": ("preuve.pdf", stream.getvalue(), "application/pdf")}
    second = api.put(PREUVE, headers=livreur, files=files)
    assert second.status_code == 200, second.text
    assert not old_path.exists()
    assert Path(second.json()["chemin_preuve_livraison"]).read_bytes() == stream.getvalue()

    assert api.patch(STATUT, headers=livreur, json={"statut": "LIVRE"}).json()["statut"] == "LIVRE"
    assert api.patch("/colis/1/priorite", json={"priorite": "BASSE"}).status_code == 409
    assert api.put(PREUVE, headers=livreur, files=photo()).status_code == 409
    assert api.get("/clients/1/colis?en_cours=false", headers=expediteur).json()["total"] == 1
    assert api.get("/clients/1/colis?en_cours=true", headers=expediteur).json()["total"] == 0
    assert api.patch("/livreurs/1", json={"id_zone": 2}).status_code == 200
    assert api.delete("/livreurs/1").status_code == 409

    suivi = client.get("/suivi/" + en_transit["numero_suivi"]).json()
    assert suivi["statut"] == "LIVRE"
    assert [event["statut"] for event in suivi["etapes"]] == [
        "CREE", "CREE", "COLLECTE", "EN_STOCK", "EN_TRANSIT", "LIVRE"
    ]


def test_echec_remplacement_conserve_preuve(api, en_transit, monkeypatch, tmp_path, livreur):
    old_path = api.put(PREUVE, headers=livreur, files=photo()).json()["chemin_preuve_livraison"]

    def fail(self, colis):
        raise RuntimeError("Erreur simulée")

    monkeypatch.setattr(ColisRepository, "save", fail)
    assert api.put(PREUVE, headers=livreur, files=photo()).status_code == 500
    assert list(tmp_path.iterdir()) == [Path(old_path)]
    assert api.get("/colis/1").json()["chemin_preuve_livraison"] == old_path
