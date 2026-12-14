
ALL_DEPARTMENTS = frozenset({
    "engineering",
    "finance",
    "it_operations",
    "operations"
})


ROLE_PERMISSIONS = {

    "engineering_employee": frozenset({
        "engineering"
    }),

    "finance_employee": frozenset({
        "finance"
    }),

    "it_employee": frozenset({
        "it_operations"
    }),

    "operations_employee": frozenset({
        "operations"
    }),

    "manager": frozenset({
        "engineering",
        "finance",
        "operations"
    }),

    "admin": ALL_DEPARTMENTS
}


def get_role_permissions(
    role: str
) -> frozenset[str]:

    return ROLE_PERMISSIONS.get(
        role,
        frozenset()
    )


def get_allowed_departments(
    roles: tuple[str, ...]
) -> set[str]:

    allowed_departments = set()

    for role in roles:

        permissions = get_role_permissions(role)

        allowed_departments.update(permissions)

    return allowed_departments


def has_department_access(
    roles: tuple[str, ...],
    department: str
) -> bool:

    allowed_departments = get_allowed_departments(
        roles
    )

    return department in allowed_departments


if __name__ == "__main__":

    from app.security.users import get_user

    test_users = [
        "employee_001",
        "employee_002",
        "employee_003",
        "employee_004",
        "employee_005",
        "manager_001",
        "admin_001"
    ]

    print("\n========== USER PERMISSIONS ==========")

    for user_id in test_users:

        user = get_user(user_id)

        departments = get_allowed_departments(
            user.roles
        )

        print("\nUser:", user.name)
        print("Roles:", user.roles)
        print("Allowed departments:", sorted(departments))

    print("\n========== ACCESS CHECK ==========")

    user = get_user("employee_001")

    print(
        "Engineering access:",
        has_department_access(user.roles, "engineering")
    )

    print(
        "Finance access:",
        has_department_access(user.roles, "finance")
    )

    print("\n========== UNKNOWN ROLE ==========")

    print(
        "Allowed departments:",
        get_allowed_departments(("unknown_role",))
    )

    print("\n========== EMPTY ROLES ==========")

    print(
        "Allowed departments:",
        get_allowed_departments(())
    )
