from Db.connection import SessionLocal
from Db.models import User


def fetch_active_users():
    session = SessionLocal()
    users = (
        session.query(User)
        .filter(
            User.is_active == True,
            User.is_verified == True
        )
        .all()
    )
    session.close()
    return users
