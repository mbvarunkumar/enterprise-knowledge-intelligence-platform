
from dataclasses import dataclass


@dataclass(frozen=True)
class User:

    user_id: str
    name: str
    department: str
    roles: tuple[str, ...]
    is_active: bool = True


# Mock user database

USERS = {

    "employee_001": User(
        user_id="employee_001",
        name="Arjun",
        department="engineering",
        roles=("engineering_employee",)
    ),

    "employee_002": User(
        user_id="employee_002",
        name="Priya",
        department="finance",
        roles=("finance_employee",)
    ),

    "employee_003": User(
        user_id="employee_003",
        name="Rahul",
        department="it_operations",
        roles=("it_employee",)
    ),

    "employee_004": User(
        user_id="employee_004",
        name="Sneha",
        department="operations",
        roles=("operations_employee",)
    ),

    "employee_005": User(
        user_id="employee_005",
        name="Vikram",
        department="engineering",
        roles=(
            "engineering_employee",
            "it_employee"
        )
    ),

    "employee_006": User(
        user_id="employee_006",
        name="Ravi",
        department="finance",
        roles=("finance_employee",),
        is_active=False
    ),

    "manager_001": User(
        user_id="manager_001",
        name="Kiran",
        department="management",
        roles=("manager",)
    ),

    "admin_001": User(
        user_id="admin_001",
        name="Administrator",
        department="administration",
        roles=("admin",)
    )
}


def get_user(user_id: str) -> User:

    if not user_id.strip():
        raise ValueError(
            "User ID cannot be empty."
        )

    user = USERS.get(user_id)

    if user is None:
        raise PermissionError(
            "User is not authorized."
        )

    if not user.is_active:
        raise PermissionError(
            "User account is inactive."
        )

    return user


if __name__ == "__main__":

    from dataclasses import asdict
    import json

    print("\n========== VALID USER ==========")

    user = get_user("employee_001")

    print(json.dumps(asdict(user), indent=4))

    print("\n========== MULTIPLE ROLES ==========")

    user = get_user("employee_005")

    print("Name:", user.name)
    print("Roles:", user.roles)

    print("\n========== UNKNOWN USER ==========")

    try:
        get_user("unknown_employee")

    except PermissionError as error:
        print("Access denied:", error)

    print("\n========== INACTIVE USER ==========")

    try:
        get_user("employee_006")

    except PermissionError as error:
        print("Access denied:", error)
