from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    LoginRequest,
    TokenResponse,
    UserResponse
)

from app.api.dependencies import CurrentUser

from app.security.authentication import login
from app.security.permissions import get_allowed_departments


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/login", response_model=TokenResponse)
def login_endpoint(request: LoginRequest):

    try:

        return login(
            user_id=request.user_id,
            password=request.password
        )

    except PermissionError:

        raise HTTPException(
            status_code=401,
            detail="Invalid user ID or password."
        ) from None


@router.get("/me", response_model=UserResponse)
def get_profile(user: CurrentUser):

    return {
        "user_id": user.user_id,
        "name": user.name,
        "department": user.department,
        "roles": list(user.roles),
        "allowed_departments": sorted(
            get_allowed_departments(user.roles)
        )
    }