import os
import firebase_admin
from firebase_admin import credentials, firestore

def initialize_firebase():
    """Use centralized secure config to initialize Firebase and return Firestore client."""
    from services.secure_config import init_firestore_client
    client = init_firestore_client()
    return client


firestore_db = initialize_firebase()
