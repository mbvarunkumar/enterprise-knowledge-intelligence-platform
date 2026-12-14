import os

from pathlib import Path
from functools import lru_cache
from dotenv import load_dotenv

from app.security.users import USERS
from app.security.password import hash_password


BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


@lru_cache(maxsize=1)
def get_credentials() -> dict[str, str]:

    employee_password = os.getenv(
        "DEMO_EMPLOYEE_PASSWORD"
    )

    manager_password = os.getenv(
        "DEMO_MANAGER_PASSWORD"
    )

    admin_password = os.getenv(
        "DEMO_ADMIN_PASSWORD"
    )

    if not all([
        employee_password,
        manager_password,
        admin_password
    ]):
        raise RuntimeError(
            "Demo credentials are not configured."
        )

    credentials = {}

    for user_id, user in USERS.items():

        if "admin" in user.roles:
            password = admin_password

        elif "manager" in user.roles:
            password = manager_password

        else:
            password = employee_password

        credentials[user_id] = hash_password(
            password
        )

    return credentials


def get_password_hash(user_id: str) -> str | None:

    return get_credentials().get(user_id)