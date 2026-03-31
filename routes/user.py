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
def signup(req: EmailRequest):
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

    # background_tasks.add_task(
    #     send_verification_email,
    #     req.email,
    #     token
    # )

    return {"message": "Signup successful. Verification email sent.", "is_active": user.is_active,"email":user.email}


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

    # Store value before closing session
    is_active = user.is_active

    session.close()

    return {
        "message": "Unsubscribed successfully",
        "is_active": is_active
    }



# -------------------- SUBSCRIBE --------------------
@router.post("/subscribe")
def subscribe(req: EmailRequest, background_tasks: BackgroundTasks):
    session = SessionLocal()

    try:
        email = req.email.strip().lower()

        user = session.query(User).filter(User.email == email).first()

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found. Please sign up first."
            )

        # Already subscribed
        if user.is_active:
            return {
                "message": "Already subscribed",
                "is_active": True
            }

        # If already verified → just reactivate
        if user.is_verified:
            user.is_active = True
            session.commit()

            return {
                "message": "Subscription reactivated",
                "is_active": True
            }

        # Not verified → resend verification
        token = str(uuid.uuid4())
        user.verification_token = token
        session.commit()

        # background_tasks.add_task(
        #     send_verification_email,
        #     email,
        #     token
        # )

        return {
            "message": "Verification email resent. Please verify to subscribe.",
            "is_active": False
        }

    finally:
        session.close()
