from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.schemas.user import RegisterUser
from app.schemas.auth import LoginRequest
from app.core.security import hash_password, verify_password, create_access_token

router = APIRouter(tags=["Authentication"])


# ============================
# REGISTER (SELF USER ONLY)
# ============================
@router.post("/register")
def register(user: RegisterUser, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
    name=user.name,
    email=user.email,
    password_hash=hash_password(user.password),   # ✅ CORRECT
    role="user",
    is_active=True
)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully"}


# ============================
# LOGIN
# ============================
@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="User is inactive")

    token = create_access_token({
        "sub": user.email,
        "user_id": user.id,
        "role": user.role     # ✅ DIRECT FROM USER TABLE
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role
    }
