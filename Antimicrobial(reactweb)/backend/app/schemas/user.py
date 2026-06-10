from pydantic import BaseModel, EmailStr
from datetime import datetime


# =============================
# Public Register Schema
# =============================
class RegisterUser(BaseModel):
    name:str
    email: EmailStr
    password: str


# =============================
# Admin Create User Schema
# =============================
class AdminUserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str


# =============================
# Response Schema
# =============================
class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
