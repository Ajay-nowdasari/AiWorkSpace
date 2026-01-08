import os
import json
import firebase_admin
from firebase_admin import credentials, firestore
from typing import Optional, Dict

SERVICE_ACCOUNT_PATH = os.path.join(os.path.dirname(__file__), "..", "service_account.json")


def _load_service_account_file(path: str = SERVICE_ACCOUNT_PATH) -> Optional[Dict]:
    try:
        path = os.path.abspath(path)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        return None
    return None


def get_firebase_cred_dict() -> Optional[Dict]:
    """Return a dict suitable for firebase credentials.Certificate.

    Priority:
    1. Environment variables (FIREBASE_PROJECT_ID, FIREBASE_CLIENT_EMAIL, FIREBASE_PRIVATE_KEY)
    2. Local `service_account.json` file (if present)."""
    project_id = os.getenv("FIREBASE_PROJECT_ID")
    client_email = os.getenv("FIREBASE_CLIENT_EMAIL")
    private_key = os.getenv("FIREBASE_PRIVATE_KEY")

    if project_id and client_email and private_key:
        # private_key stored with literal \n newlines in env — convert to real newlines
        private_key = private_key.replace("\\n", "\n")
        return {
            "type": "service_account",
            "project_id": project_id,
            "client_email": client_email,
            "private_key": private_key,
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        }

    # fallback to local service account file
    sa = _load_service_account_file()
    if sa:
        return sa

    return None


def init_firestore_client() -> Optional[firestore.Client]:
    """Initialise Firebase app if credentials are available and return a Firestore client.

    Returns None when credentials are not found (app can run in demo mode)."""
    cred_dict = get_firebase_cred_dict()
    if cred_dict is None:
        return None

    try:
        if not firebase_admin._apps:
            cred = credentials.Certificate(cred_dict)
            firebase_admin.initialize_app(cred)
        return firestore.client()
    except Exception:
        return None


def get_env_var(name: str, default: Optional[str] = None) -> Optional[str]:
    """Return environment variable or default. Use this centrally for secret access."""
    return os.getenv(name, default)
