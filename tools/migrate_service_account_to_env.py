"""Helper: read local service_account.json and print shell-friendly export commands.

This script prints commands to set env vars. It does NOT write files.
Usage (PowerShell):
    python tools/migrate_service_account_to_env.py
"""
import json
import os

SA_PATH = os.path.join(os.path.dirname(__file__), "..", "service_account.json")

if not os.path.exists(SA_PATH):
    print("No local service_account.json found at:", SA_PATH)
    raise SystemExit(1)

with open(SA_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

private_key = data.get("private_key", "")
# Escape newlines for env storage
escaped_key = private_key.replace("\n", "\\n")

print("# PowerShell (session):")
print(f"$env:FIREBASE_PROJECT_ID = \"{data.get('project_id', '')}\"")
print(f"$env:FIREBASE_CLIENT_EMAIL = \"{data.get('client_email', '')}\"")
print(f"$env:FIREBASE_PRIVATE_KEY = \"{escaped_key}\"")
print("# Note: do NOT commit these values to source control.")