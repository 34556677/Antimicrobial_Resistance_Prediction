from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.schemas.user import AdminUserCreate, UserOut
from app.core.security import hash_password

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

ALLOWED_ROLES = {"admin", "doctor", "lab_tech"}

# ============================
# ADMIN: CREATE USER
# ============================
@router.post("/users", response_model=UserOut)
def create_user(
    user: AdminUserCreate,
    db: Session = Depends(get_db),
):
    if user.role not in ALLOWED_ROLES:
        raise HTTPException(status_code=400, detail="Invalid role")

    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    new_user = User(
        name=user.name,
        email=user.email,
        password_hash=hash_password(user.password),
        role=user.role,
        is_active=True
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# ============================
# ADMIN: LIST USERS
# ============================
@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).filter(User.role != "admin").all()


# ============================
# ADMIN: TOGGLE ACTIVE
# ============================
@router.patch("/users/{user_id}")
def toggle_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = not user.is_active
    db.commit()

    return {
        "message": "User status updated",
        "is_active": user.is_active
    }
