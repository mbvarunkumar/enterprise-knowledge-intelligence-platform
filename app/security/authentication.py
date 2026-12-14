from functools import lru_cache

from app.security.users import get_user, User

from app.security.credentials import get_password_hash

from app.security.password import (
    hash_password,
    verify_password
)

from app.security.jwt_handler import (
    create_access_token,
    decode_access_token,
    JWT_EXPIRE_MINUTES
)


@lru_cache(maxsize=1)
def get_dummy_hash() -> str:

    return hash_password(
        "dummy-password-not-for-login"
    )


def authenticate_user(
    user_id: str,
    password: str
) -> User:

    user_id = user_id.strip()

    stored_hash = get_password_hash(user_id)

    if stored_hash is None:

        verify_password(
            password,
            get_dummy_hash()
        )

        raise PermissionError(
            "Invalid user ID or password."
        )

    if not verify_password(
        password,
        stored_hash
    ):

        raise PermissionError(
            "Invalid user ID or password."
        )

    try:

        user = get_user(user_id)

    except (PermissionError, ValueError):

        raise PermissionError(
            "Invalid user ID or password."
        ) from None

    return user


def login(
    user_id: str,
    password: str
) -> dict:

    user = authenticate_user(
        user_id,
        password
    )

    access_token = create_access_token(
        user.user_id
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": JWT_EXPIRE_MINUTES * 60
    }


def get_authenticated_user(token: str) -> User:

    user_id = decode_access_token(token)

    user = get_user(user_id)

    return user


if __name__ == "__main__":

    import os

    password = os.getenv(
        "DEMO_EMPLOYEE_PASSWORD"
    )

    print("\n===== VALID LOGIN =====")

    result = login(
        "employee_001",
        password
    )

    token = result["access_token"]

    print("Token generated:", bool(token))

    print("Token type:", result["token_type"])

    print("Expires in:", result["expires_in"])


    print("\n===== TOKEN VERIFICATION =====")

    user = get_authenticated_user(token)

    print("User ID:", user.user_id)
    print("Name:", user.name)
    print("Department:", user.department)
    print("Roles:", user.roles)


    print("\n===== INVALID PASSWORD =====")

    try:

        login(
            "employee_001",
            "wrongpassword"
        )

    except PermissionError as error:

        print("Access denied:", error)

    else:

        raise AssertionError(
            "Invalid password was accepted."
        )


    print("\n===== INVALID TOKEN =====")

    try:

        get_authenticated_user(
            "invalid.jwt.token"
        )

    except PermissionError as error:

        print("Access denied:", error)

    else:

        raise AssertionError(
            "Invalid token was accepted."
        )


    print("\n===== INACTIVE USER =====")

    try:

        login(
            "employee_006",
            password
        )

    except PermissionError as error:

        print("Access denied:", error)

    else:

        raise AssertionError(
            "Inactive user was accepted."
        )


    print("\nAll authentication smoke tests passed.")