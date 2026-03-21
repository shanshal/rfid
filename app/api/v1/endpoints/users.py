from fastapi import APIRouter, HTTPException, status

from app.schemas.user import UserCreate, UserRead
from app.services.user_service import create_user, list_users

router = APIRouter()


@router.get("/", response_model=list[UserRead])
def get_users() -> list[UserRead]:
    users = list_users()
    return [UserRead(id=user.id, name=user.name, email=user.email) for user in users]


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user_route(payload: UserCreate) -> UserRead:
    try:
        user = create_user(name=payload.name, email=payload.email)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error

    return UserRead(id=user.id, name=user.name, email=user.email)
