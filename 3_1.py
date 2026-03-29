from fastapi import FastAPI
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional

app = FastAPI(title="Task 3.1")


class UserCreate(BaseModel):
    """Модель пользователя"""

    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: Optional[int] = Field(None, ge=1, le=150)
    is_subscribed: bool = False

    @validator("name")
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError("Имя не может быть пустым")
        return v.strip()

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Alice",
                "email": "alice@example.com",
                "age": 25,
                "is_subscribed": True
            }
        }


@app.post("/create_user", response_model=UserCreate, status_code=201)
async def create_user(user: UserCreate):
    return user