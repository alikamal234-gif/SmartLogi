"""Vérification locale avec un secret temporaire et sans accès à la base."""
import os
import secrets

import jwt


def main():
    os.environ["JWT_SECRET_KEY"] = secrets.token_urlsafe(48)
    os.environ["JWT_EXPIRE_MINUTES"] = "60"
    from app.core.security import (
        create_access_token, decode_access_token, hash_password, verify_password
    )

    password = secrets.token_urlsafe(24)
    hashed_password = hash_password(password)
    assert password != hashed_password
    assert verify_password(password, hashed_password)
    assert not verify_password("incorrect", hashed_password)

    token = create_access_token(utilisateur_id=1, role="GESTIONNAIRE")
    payload = decode_access_token(token)
    assert payload["sub"] == "1"
    assert payload["role"] == "GESTIONNAIRE"
    assert payload["exp"] - payload["iat"] == 3600

    try:
        decode_access_token("invalid_token")
    except jwt.InvalidTokenError:
        print("Vérifications bcrypt et JWT réussies.")
    else:
        raise AssertionError("Un token invalide a été accepté")


if __name__ == "__main__":
    main()
