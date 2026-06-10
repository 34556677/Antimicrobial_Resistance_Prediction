from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.schemas.user import UserOut
from app.core.dependencies import get_current_user, require_admin

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

# ======================================================
# 👤 GET CURRENT USER PROFILE
# ======================================================
@router.get("/me", response_model=UserOut)
def read_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


# ======================================================
# 👥 ADMIN: LIST ALL USERS
# ======================================================
@router.get("/", response_model=list[UserOut])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin)
):
    return db.query(User).all()


# ======================================================
# ❌ ADMIN: DEACTIVATE USER
# ======================================================
@router.delete("/{user_id}")
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin)
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = False
    db.commit()

    return {"message": "User deactivated"}
