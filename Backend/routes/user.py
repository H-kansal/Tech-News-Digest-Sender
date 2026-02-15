from fastapi import APIRouter, BackgroundTasks,HTTPException
from pydantic import BaseModel, EmailStr
from Db.connection import SessionLocal
from Db.models import User
from Helper.verifyEmail import send_verification_email
import uuid

router = APIRouter()


class EmailRequest(BaseModel):
    email: EmailStr


@router.post("/signup")
def signup(req: EmailRequest, background_tasks: BackgroundTasks):
    session = SessionLocal()

    user = session.query(User).filter(User.email == req.email).first()
    if user:
        session.close()
        return {"message": "Email already registered. Please verify.","is_active": user.is_active}

    token = str(uuid.uuid4())

    user = User(
        id=str(uuid.uuid4()),
        email=req.email,
        is_active=True,
        is_verified=True,
        verification_token=token
    )

    session.add(user)
    session.commit()
    session.close()

    background_tasks.add_task(
        send_verification_email,
        req.email,
        token
    )

    return {"message": "Signup successful. Verification email sent.", "is_active": user.is_active}


# -------------------- VERIFY / SUBSCRIBE --------------------
@router.get("/verify")
def verify(token: str):
    session = SessionLocal()

    user = session.query(User).filter(
        User.verification_token == token
    ).first()

    if not user:
        session.close()
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    user.is_verified = True
    user.is_active = True
    user.verification_token = None  # invalidate token

    session.commit()
    session.close()

    return {"message": "Email verified successfully"}


# -------------------- UNSUBSCRIBE --------------------
@router.post("/unsubscribe")
def unsubscribe(req: EmailRequest):
    session = SessionLocal()
    email = req.email.strip().lower()
    user = session.query(User).filter(User.email == email).first()
    if not user:
        session.close()
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = False

    session.commit()
    session.close()
    
    return {"message": "Unsubscribed successfully"}



# -------------------- SUBSCRIBE --------------------
@router.post("/subscribe")
def subscribe(req: EmailRequest, background_tasks: BackgroundTasks):
    session = SessionLocal()

    user = session.query(User).filter(User.email == req.email).first()

    if not user:
        session.close()
        raise HTTPException(status_code=404, detail="User not found. Please sign up first.")

    if user.is_active:
        session.close()
        return {"message": "Already subscribed"}

    # If user was verified earlier, just activate
    if user.is_verified:
        user.is_active = True
        session.commit()
        session.close()
        return {"message": "Subscription reactivated"}

    # User not verified → resend verification email
    token = str(uuid.uuid4())
    user.verification_token = token

    session.commit()
    session.close()

    # background_tasks.add_task(
    #     send_verification_email,
    #     req.email,
    #     token
    # )

    return {"message": "Verification email resent. Please verify to subscribe."}
