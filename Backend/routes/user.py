from fastapi import APIRouter
from pydantic import BaseModel
from Db.connection import SessionLocal
from Db.models import User
import uuid

router = APIRouter()

class EmailRequest(BaseModel):
    email: str


@router.post("/signup")
def signup(req: EmailRequest):
    session = SessionLocal()

    user = session.query(User).filter(User.email == req.email).first()

    if user:
        return {"message": "Check your email to confirm"}
    
    user = User(
        id=str(uuid.uuid4()),
        email=req.email,
        is_active=True,
        is_verified=True,
    )
    
    session.add(user)
    session.commit()
    session.close()

    return {"message": "Verification email sent"}


@router.post("/unsubscribe")
def unsubscribe(req: EmailRequest):
    session = SessionLocal()

    session.query(User)\
        .filter(User.email == req.email)\
        .update({"is_active": False})

    session.commit()
    session.close()

    return {"message": "Unsubscribed"}


@router.get("/verify")
def verify(email: str):
    session = SessionLocal()

    session.query(User)\
        .filter(User.email == email)\
        .update({
            "is_verified": True,
            "is_active": True
        })

    session.commit()
    session.close()

    return {"message": "Subscription confirmed"}
