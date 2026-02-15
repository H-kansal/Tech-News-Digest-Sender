import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os

load_dotenv()
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_ADDRESS = os.getenv("MY_EMAIL")
EMAIL_PASSWORD = os.getenv("APP_PASSWORD")


def send_verification_email(to_email: str, token: str):
    verify_link = f"http://localhost:8000/verify?token={token}"

    subject = "Verify your email"
    body = f"""
    Hi,

    Please verify your email by clicking the link below:

    {verify_link}

    If you did not sign up, please ignore this email.
    """

    msg = MIMEMultipart()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    server.send_message(msg)
    server.quit()
