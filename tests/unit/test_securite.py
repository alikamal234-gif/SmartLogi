from app.core.security import hash_password, verify_password


def test_hachage_et_verification():
    mot_de_passe = "un-mot-de-passe-de-test"
    empreinte = hash_password(mot_de_passe)

    assert empreinte != mot_de_passe
    assert verify_password(mot_de_passe, empreinte)
    assert not verify_password("autre-mot-de-passe", empreinte)
    assert not verify_password("é" * 37, empreinte)
