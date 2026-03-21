from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=r"^\S+@\S+\.\S+$")


class UserRead(BaseModel):
    id: int
    name: str
    email: str
