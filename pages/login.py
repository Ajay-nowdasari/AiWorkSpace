import streamlit as st
from services.firebase_init import initialize_firebase
import requests
import os

st.set_page_config(
    page_title="AI Workspace Login",
    page_icon="🔑",
    layout="centered"
)

# ------------------ STYLING ------------------
# ------------------ WHITE/BLACK MONOCHROME STYLING ------------------
# st.markdown("""
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

# :root {
#   --white: #FFFFFF;
#   --black: #0A0A0A;
#   --gray-900: #111827;
#   --gray-800: #1F2937;
#   --gray-700: #374151;
#   --gray-100: #F3F4F6;
#   --gray-50: #F9FAFB;
# }

# html, body, .stApp {
#   height: 100%;
#   font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
#   background: var(--white);
#   color: var(--black);
#   overflow-x: hidden;
# }

# /* Subtle white glow orb */
# .stApp::before {
#   content: '';
#   position: absolute;
#   left: -10%;
#   top: -20%;
#   width: 60rem;
#   height: 60rem;
#   background: radial-gradient(circle at 20% 20%, rgba(248,250,252,0.6), transparent 70%);
#   filter: blur(60px);
#   animation: subtleFloat 12s ease-in-out infinite;
#   z-index: 0;
# }

# @keyframes subtleFloat {
#   0%, 100% { transform: translateY(0px); opacity: 0.6; }
#   50% { transform: translateY(8px); opacity: 0.8; }
# }

# /* Pure Glass Cards */
# [data-testid="stVerticalBlock"] > div:nth-child(2) {
#   position: relative;
#   z-index: 2;
#   background: var(--white);
#   backdrop-filter: blur(20px);
#   padding: 48px;
#   border-radius: 20px;
#   border: 1px solid rgba(0,0,0,0.05);
#   box-shadow: 
#     0 20px 60px rgba(0,0,0,0.08),
#     0 1px 0 rgba(255,255,255,0.9) inset;
#   transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
# }

# [data-testid="stVerticalBlock"] > div:nth-child(2):hover {
#   transform: translateY(-4px);
#   box-shadow: 
#     0 30px 80px rgba(0,0,0,0.12),
#     0 0 0 1px rgba(255,255,255,1),
#     0 1px 0 rgba(255,255,255,1) inset;
# }

# /* Typography */
# .title-text {
#   font-size: 2.2rem;
#   font-weight: 800;
#   color: var(--black);
#   margin: 0;
#   letter-spacing: -0.02em;
#   display: inline-flex;
#   align-items: center;
#   gap: 0.8rem;
# }

# .subtitle-text, .card-sub {
#   color: var(--gray-700);
#   font-weight: 400;
# }

# .card-title {
#   font-size: 1.25rem;
#   font-weight: 700;
#   color: var(--black);
#   margin-bottom: 8px;
# }

# .field-label {
#   color: var(--gray-700);
#   font-size: 0.875rem;
#   font-weight: 500;
#   margin-bottom: 4px;
# }

# /* Clean Inputs */
# input[type="text"], input[type="password"] {
#   width: 100%;
#   padding: 14px 18px;
#   border-radius: 12px;
#   border: 2px solid rgba(0,0,0,0.08);
#   background: var(--white);
#   color: var(--black);
#   font-size: 0.95rem;
#   font-weight: 500;
#   transition: all 0.2s ease;
#   box-shadow: 0 2px 8px rgba(0,0,0,0.04);
# }

# input[type="text"]:focus, input[type="password"]:focus {
#   outline: none;
#   border-color: var(--black);
#   box-shadow: 
#     0 0 0 3px rgba(0,0,0,0.05),
#     0 8px 24px rgba(0,0,0,0.08);
#   transform: translateY(-1px);
# }

# /* Monochrome Buttons */
# div.stButton > button {
#   width: 100%;
#   height: 3.6em;
#   border-radius: 12px;
#   background: var(--black);
#   color: var(--white);
#   border: 2px solid var(--black);
#   font-weight: 600;
#   font-size: 1rem;
#   letter-spacing: 0.025em;
#   text-transform: uppercase;
#   transition: all 0.2s ease;
#   box-shadow: 
#     0 8px 24px rgba(0,0,0,0.15),
#     0 2px 0 rgba(0,0,0,0.1) inset;
# }

# div.stButton > button:hover {
#   background: var(--white);
#   color: var(--black);
#   border-color: var(--black);
#   transform: translateY(-2px);
#   box-shadow: 
#     0 12px 32px rgba(0,0,0,0.2),
#     0 0 0 3px rgba(0,0,0,0.1);
# }

# .create-btn button {
#   background: transparent;
#   border: 2px solid var(--gray-700);
#   color: var(--gray-700);
#   height: 3rem;
# }

# .create-btn button:hover {
#   background: var(--gray-700);
#   color: var(--white);
# }

# /* Links */
# .forgot-link {
#   color: var(--black);
#   text-decoration: none;
#   font-weight: 600;
#   transition: color 0.2s ease;
# }

# .forgot-link:hover {
#   color: var(--gray-700);
# }

# /* Lists */
# .hero .benefits {
#   list-style: none;
#   padding: 0;
#   margin-top: 16px;
#   color: var(--gray-700);
# }

# .hero .benefits li {
#   margin: 10px 0;
#   padding-left: 20px;
#   position: relative;
#   font-weight: 500;
# }

# .hero .benefits li:before {
#   content: '→';
#   position: absolute;
#   left: 0;
#   color: var(--black);
#   font-weight: 800;
#   font-size: 1.1rem;
# }

# /* Responsive */
# @media (max-width: 900px) {
#   [data-testid="stVerticalBlock"] > div:nth-child(2) { 
#     padding: 32px 24px; 
#     margin: 0 16px; 
#   }
#   .title-text { font-size: 1.2rem; }
# }

# /* DARK MODE - Pure Black/White */
# @media (prefers-color-scheme: dark) {
#   :root {
#     --white: #0A0A0A;
#     --black: #FFFFFF;
#     --gray-900: #F9FAFB;
#     --gray-800: #F3F4F6;
#     --gray-700: #D1D5DB;
#     --gray-100: #374151;
#     --gray-50: #4B5563;
#   }
# @media (prefers-color-scheme: light) {
#   :root {
#     --white: #FFFFFF;
#     --black: #0A0A0A;
#     --gray-900: #1F2937;
#     --gray-800: #374151;
#     --gray-700: #4B5563;
#     --gray-100: #F9FAFB;
#     --gray-50: #F3F4F6;
#   }
  
#   html, body, .stApp {
#     background: var(--white);
#     color: var(--black);
#   }
  
#   .stApp::before {
#     background: radial-gradient(circle at 20% 20%, rgba(55,65,81,0.4), transparent 70%);
#   }
  
#   /* Invert all elements for dark mode */
#   [data-testid="stVerticalBlock"] > div:nth-child(2) {
#     background: rgba(10,10,10,0.95);
#     border-color: rgba(255,255,255,0.1);
#     box-shadow: 
#       0 20px 60px rgba(0,0,0,0.4),
#       0 1px 0 rgba(10,10,10,0.9) inset;
#   }
  
#   input[type="text"], input[type="password"] {
#     background: rgba(10,10,10,0.95);
#     border-color: rgba(255,255,255,0.2);
#     color: var(--black);
#   }
  
#   input[type="text"]:focus, input[type="password"]:focus {
#     border-color: var(--black);
#     box-shadow: 
#       0 0 0 3px rgba(255,255,255,0.1),
#       0 8px 24px rgba(0,0,0,0.4);
#   }
  
#   div.stButton > button {
#     background: var(--black);
#     border-color: var(--black);
#     color: var(--white);
#   }
  
#   div.stButton > button:hover {
#     background: var(--white);
#     color: var(--black);
#   }
  
#   .card-title, .title-text { color: var(--black); }
#   .subtitle-text, .card-sub, .field-label { color: var(--gray-700); }
#   .forgot-link { color: var(--black); }
#   .hero .benefits li:before { color: var(--black); }
# }

# /* Streamlit Header & Sidebar */
# .stHeader, [data-testid="stHeader"] {
#   background: rgba(255,255,255,0.95) !important;
#   backdrop-filter: blur(20px) !important;
#   box-shadow: 0 4px 20px rgba(0,0,0,0.08) !important;
# }

# [data-testid="stSidebar"] {
#   background: rgba(255,255,255,0.95) !important;
#   backdrop-filter: blur(25px) !important;
#   box-shadow: 4px 0 24px rgba(0,0,0,0.1) !important;
# }

# @media (prefers-color-scheme: dark) {
#   .stHeader, [data-testid="stHeader"] {
#     background: rgba(10,10,10,0.95) !important;
#     box-shadow: 0 4px 20px rgba(0,0,0,0.4) !important;
#   }
  
#   [data-testid="stSidebar"] {
#     background: rgba(10,10,10,0.95) !important;
#     box-shadow: 4px 0 24px rgba(0,0,0,0.3) !important;
#   }
# }
# </style>
# """, unsafe_allow_html=True)

# ------------------ FIREBASE INIT ------------------
firestore_db = initialize_firebase()

# ------------------ FIREBASE SIGN-IN ------------------
def firebase_sign_in(email, password):
    api_key = os.getenv("FIREBASE_WEB_API_KEY")
    if not api_key:
        # Demo mode: accept any credentials for local runs
        class DemoResp:
            status_code = 200
            def json(self):
                return {"localId": "demo_user", "email": email}
        return DemoResp()

    url = (
        "https://identitytoolkit.googleapis.com/v1/"
        f"accounts:signInWithPassword?key={api_key}"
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

# ------------------ SESSION INIT ------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ------------------ UI ------------------
# Hero + form two-column layout (left: benefits, right: login)
left, right = st.columns([1.1, 1])
with left:
    st.markdown("""
    <div class='hero'>
      <div>
        <h1 class='title-text'><span class='rocket'>🚀</span> AI Workspace</h1>
        <p class='subtitle-text'>Smart tools for faster learning — personalized suggestions, instant feedback, and polished study helpers.</p>
        <ul class='benefits'>
            <li>Interactive tutoring tailored to your level</li>
            <li>Fast summarization of notes and lectures</li>
            <li>Sleek, jury-ready slide & writing helpers</li>
        </ul>
                </div>
    </div>
    """, unsafe_allow_html=True)
with right:
    # st.markdown("<div class='card-outer'>", unsafe_allow_html=True)
    st.markdown("<h3 class='card-title'>Welcome back</h3>", unsafe_allow_html=True)
    st.markdown("<p class='card-sub'>Sign in to access your AI learning workspace</p>", unsafe_allow_html=True)
    st.markdown("<div class='field-label'>Email</div>", unsafe_allow_html=True)
    email = st.text_input("", key="email_field", placeholder="student@example.edu")
    st.markdown("<div class='field-label'>Password</div>", unsafe_allow_html=True)
    password = st.text_input("", type="password", key="password_field", placeholder="Enter your password")
    st.markdown("<div class='helper-row'><a class='forgot-link' href='#'>Forgot password?</a></div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ------------------ SIDE-BY-SIDE BUTTONS ------------------
col1, col2 = st.columns([1, 1], gap="medium")
st.markdown("---")
with col2:
    if st.button("🔐 Sign In", use_container_width=True):
        if not email or not password:
            st.warning("Please enter email and password")
        else:
            res = firebase_sign_in(email, password)
            if res.status_code == 200:
                data = res.json()
                uid = data["localId"]

                if firestore_db:
                    try:
                        from firebase_admin import firestore as _firestore
                        user_ref = firestore_db.collection("users").document(uid)
                        if not user_ref.get().exists:
                            user_ref.set({
                                "profile": {
                                    "email": email,
                                    "name": email.split("@")[0],
                                    "level": "student",
                                    "created_at": _firestore.SERVER_TIMESTAMP
                                }
                            })
                    except Exception as e:
                        st.warning(f"Could not write to Firestore: {e}")
                else:
                    st.info("Running in demo mode: user profile not saved to Firestore.")

                st.session_state.logged_in = True
                st.session_state.user_uid = uid
                st.session_state.user_email = email
                st.success("Login successful")
                st.switch_page("AIMentor.py")
            else:
                st.error(res.json()["error"]["message"].replace("_", " ").title())
with col1:
    if st.button("🚀 Create New Account", use_container_width=True):
        st.switch_page("pages/register.py")
