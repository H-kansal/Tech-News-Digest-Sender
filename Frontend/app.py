import streamlit as st
import requests

st.set_page_config(page_title="AI Digest Signup")

st.title("🧠 Daily AI Digest")

menu = st.sidebar.selectbox("Menu", ["Sign Up", "Unsubscribe"])

# ---------------- SIGN UP ----------------
if menu == "Sign Up":
    st.subheader("Get daily AI updates in your inbox")

    email = st.text_input("Email address")

    if st.button("Sign Up"):
        if not email:
            st.error("Please enter an email")
        else:
            resp = requests.post(
                "http://localhost:8000/signup",
                json={"email": email}
            )
            if resp.status_code == 200:
                st.success(
                    "Check your email to confirm your subscription!"
                )
            else:
                st.error(resp.json().get("error", "Signup failed"))

# ---------------- UNSUBSCRIBE ----------------
if menu == "Unsubscribe":
    st.subheader("Unsubscribe from daily emails")

    email = st.text_input("Email address")

    if st.button("Unsubscribe"):
        resp = requests.post(
            "http://localhost:8000/unsubscribe",
            json={"email": email}
        )
        if resp.status_code == 200:
            st.success("You have been unsubscribed")
        else:
            st.error("Error unsubscribing")
