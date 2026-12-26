import bcrypt
import jwt

from datetime import datetime, timedelta, timezone
from app.core.config import JWT_SECRET_KEY, JWT_EXPIRE_MINUTES

ALGORITHM = "HS256"



def hash_password(password: str) -> str:

    salt = bcrypt.gensalt()

    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        salt
    )

    return hashed_password.decode("utf-8")




def verify_password(
    password: str,
    hashed_password: str
) -> bool:

    if len(password.encode("utf-8")) > 72:
        return False

    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )



def create_access_token(
    utilisateur_id: int,
    role: str
) -> str:

    now = datetime.now(timezone.utc)

    expiration = now + timedelta(
        minutes=JWT_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(utilisateur_id),
        "role": role,
        "iat": now,
        "exp": expiration
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=ALGORITHM
    )



def decode_access_token(token: str) -> dict:

    return jwt.decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[ALGORITHM],
        options={
            "require": ["sub", "exp"]
        }
    )
