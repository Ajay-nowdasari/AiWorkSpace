import streamlit as st
from services.firebase_init import initialize_firebase
import requests
import os

st.set_page_config(
    page_title="AI Workspace Register",
    page_icon="🛡️",
    layout="centered"
)

# ------------------ STYLING ------------------
# st.markdown("""
# <style>
# .stApp { background-color: #FAF8F7; }
# [data-testid="stVerticalBlock"] > div:nth-child(2) {
#     background-color: white;
#     padding: 40px;
#     border-radius: 25px;
#     border: 1px solid #E0DEDD;
#     box-shadow: 0px 4px 20px rgba(0,0,0,0.03);
# }
# .title-text { text-align: center; font-weight: 800; font-size: 2.2rem; }
# .subtitle-text { text-align: center; color: #666; margin-bottom: 30px; }
# div.stButton > button {
#     width: 100%;
#     border-radius: 50px;
#     height: 3.5em;
#     background-color: #1A1A1A;
#     color: white;
#     border: none;
#     font-weight: 600;
# }
# </style>
# """, unsafe_allow_html=True)

# ------------------ FIREBASE INIT ------------------
firestore_db = initialize_firebase()

# ------------------ FIREBASE SIGN-UP (REST) ------------------
def firebase_sign_up(email, password):
    api_key = os.getenv("FIREBASE_WEB_API_KEY")
    if not api_key:
        # Demo behavior
        class DemoResp:
            status_code = 200
            def json(self):
                return {"localId": "demo_user", "email": email}
        return DemoResp()

    url = (
        "https://identitytoolkit.googleapis.com/v1/"
        f"accounts:signUp?key={api_key}"
    )
    payload = {
        "email": email,
        "password": password,
        "returnSecureToken": True
    }
    try:
        return requests.post(url, json=payload, timeout=10)
    except Exception as e:
        class ErrResp:
            status_code = 500
            def json(self_inner):
                return {"error": {"message": str(e)}}
        return ErrResp()

# ------------------ UI ------------------
st.markdown("<h1 class='title-text'>🛡️ Create Account</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle-text'>Join the AI Workspace</p>", unsafe_allow_html=True)

email = st.text_input("📧 Email")
password = st.text_input("🔒 Password", type="password")
confirm_password = st.text_input("🔒 Confirm Password", type="password")

# ------------------ REGISTER LOGIC ------------------
if st.button("Sign Up"):
    if not email or not password or not confirm_password:
        st.warning("Please fill in all fields")
    elif password != confirm_password:
        st.error("Passwords do not match")
    elif len(password) < 6:
        st.error("Password must be at least 6 characters")
    else:
        res = firebase_sign_up(email, password)
        if res.status_code == 200:
            data = res.json()
            uid = data["localId"]

            if firestore_db:
                try:
                    from firebase_admin import firestore as _firestore
                    firestore_db.collection("users").document(uid).set({
                        "profile": {
                            "email": email,
                            "name": email.split("@")[0],
                            "level": "student",
                            "created_at": _firestore.SERVER_TIMESTAMP
                        },
                        "preferences": {
                            "font": "Poppins",
                            "tone": "professional",
                            "theme": "light"
                        }
                    })
                except Exception as e:
                    st.warning(f"Could not write to Firestore: {e}")
            else:
                st.info("Running in demo mode: account not saved to Firestore.")

            st.success("Account created successfully. Please sign in.")
            st.switch_page("pages/login.py")
        else:
            st.error(res.json()["error"]["message"].replace("_", " ").title())

# ------------------ FOOTER ------------------
st.markdown("---")
if st.button("Already have an account? Sign In"):
    st.switch_page("pages/login.py")
