from pwdlib import PasswordHash


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:

    if not password.strip():
        raise ValueError("Password cannot be empty.")

    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hasher.verify(
        plain_password,
        hashed_password
    )


if __name__ == "__main__":

    password = "TechNova@Test123"

    hashed = hash_password(password)

    print("Hashed password:", hashed)

    print(
        "Correct password:",
        verify_password(password, hashed)
    )

    print(
        "Incorrect password:",
        verify_password("wrongpassword", hashed)
    )