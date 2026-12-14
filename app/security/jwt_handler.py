import os
import jwt

from pathlib import Path
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

JWT_ALGORITHM = "HS256"

JWT_EXPIRE_MINUTES = int(
    os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

JWT_ISSUER = os.getenv("JWT_ISSUER", "technova")

JWT_AUDIENCE = os.getenv("JWT_AUDIENCE", "technova-api")


def validate_configuration() -> None:

    if not JWT_SECRET_KEY or len(JWT_SECRET_KEY) < 32:
        raise RuntimeError(
            "A strong JWT secret key is required."
        )

    if JWT_EXPIRE_MINUTES <= 0:
        raise RuntimeError(
            "JWT expiration must be positive."
        )


def create_access_token(user_id: str) -> str:

    validate_configuration()

    if not user_id.strip():
        raise ValueError("User ID cannot be empty.")

    now = datetime.now(timezone.utc)

    payload = {
        "sub": user_id,
        "iat": now,
        "exp": now + timedelta(
            minutes=JWT_EXPIRE_MINUTES
        ),
        "iss": JWT_ISSUER,
        "aud": JWT_AUDIENCE
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )


def decode_access_token(token: str) -> str:

    validate_configuration()

    try:

        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            issuer=JWT_ISSUER,
            audience=JWT_AUDIENCE,
            options={
                "require": [
                    "sub",
                    "iat",
                    "exp",
                    "iss",
                    "aud"
                ]
            }
        )

        user_id = payload["sub"]

        if not isinstance(user_id, str):
            raise PermissionError("Invalid token identity.")

        if not user_id.strip():
            raise PermissionError("Invalid token identity.")

        return user_id

    except jwt.ExpiredSignatureError:

        raise PermissionError(
            "Access token has expired."
        ) from None

    except jwt.InvalidTokenError:

        raise PermissionError(
            "Invalid access token."
        ) from None