
from dataclasses import dataclass

from app.security.users import get_user
from app.security.permissions import get_allowed_departments


@dataclass(frozen=True)
class AccessContext:

    user_id: str
    roles: tuple[str, ...]
    allowed_departments: frozenset[str]


def resolve_access(
    user_id: str,
    requested_department: str | None = None
) -> AccessContext:

    user = get_user(user_id)

    allowed_departments = get_allowed_departments(
        user.roles
    )

    if not allowed_departments:
        raise PermissionError(
            "User has no document access permissions."
        )

    if requested_department is not None:

        requested_department = requested_department.strip()

        if requested_department not in allowed_departments:
            raise PermissionError(
                "Access denied to requested department."
            )

        allowed_departments = {requested_department}

    return AccessContext(
        user_id=user.user_id,
        roles=user.roles,
        allowed_departments=frozenset(
            allowed_departments
        )
    )


def build_metadata_filter(
    access_context: AccessContext
) -> dict:

    departments = sorted(
        access_context.allowed_departments
    )

    if not departments:
        raise PermissionError(
            "No authorized departments available."
        )

    if len(departments) == 1:

        return {
            "department": departments[0]
        }

    return {
        "department": {
            "$in": departments
        }
    }


def is_document_authorized(
    document: dict,
    access_context: AccessContext
) -> bool:

    metadata = document.get("metadata")

    if not isinstance(metadata, dict):
        return False

    department = metadata.get("department")

    if not isinstance(department, str):
        return False

    return department in access_context.allowed_departments


def validate_retrieved_documents(
    documents: list[dict],
    access_context: AccessContext
) -> None:

    for document in documents:

        if not is_document_authorized(
            document,
            access_context
        ):

            raise PermissionError(
                "Unauthorized document detected "
                "in retrieval results."
            )


if __name__ == "__main__":

    import json

    test_cases = [
        ("employee_001", None),
        ("employee_005", None),
        ("manager_001", None),
        ("admin_001", None),
        ("employee_001", "engineering"),
        ("employee_001", "finance"),
        ("employee_006", None),
        ("unknown_employee", None)
    ]

    for user_id, department in test_cases:

        print("\n" + "=" * 50)
        print("User ID:", user_id)
        print("Requested department:", department)

        try:

            access = resolve_access(
                user_id,
                department
            )

            metadata_filter = build_metadata_filter(
                access
            )

            print("Status: Access granted")

            print(
                "Allowed departments:",
                sorted(access.allowed_departments)
            )

            print(
                "Metadata filter:",
                json.dumps(metadata_filter, indent=4)
            )

        except PermissionError as error:

            print("Status: Access denied")
            print("Reason:", error)

    print("\n========== DOCUMENT VALIDATION ==========")

    access = resolve_access("employee_001")

    engineering_document = {
        "id": "doc_001",
        "metadata": {
            "department": "engineering"
        }
    }

    finance_document = {
        "id": "doc_002",
        "metadata": {
            "department": "finance"
        }
    }

    print(
        "Engineering document:",
        is_document_authorized(
            engineering_document,
            access
        )
    )

    print(
        "Finance document:",
        is_document_authorized(
            finance_document,
            access
        )
    )

    print(
        "Missing metadata:",
        is_document_authorized({}, access)
    )

    try:

        validate_retrieved_documents(
            [engineering_document, finance_document],
            access
        )

    except PermissionError as error:

        print("Security check passed:", error)

    print("\n========== EMPTY PERMISSIONS ==========")

    try:

        empty_access = AccessContext(
            user_id="test_employee",
            roles=(),
            allowed_departments=frozenset()
        )

        build_metadata_filter(empty_access)

    except PermissionError as error:

        print("Security check passed:", error)
