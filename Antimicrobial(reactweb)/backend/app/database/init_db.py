from app.database.db import engine
from app.database.base import Base
from app.models.role import Role
from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(bind=engine)


def init_db():
    # Create tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    # Insert default roles if missing
    roles = ["user", "admin", "doctor", "technician"]

    for r in roles:
        exists = db.query(Role).filter(Role.role_name == r).first()
        if not exists:
            db.add(Role(role_name=r))

    db.commit()
    db.close()
