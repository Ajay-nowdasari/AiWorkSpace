# Secrets & Credentials (Security Best Practices)

This project keeps all sensitive credentials out of source control.

Recommended approaches:

- Use environment variables (preferred) for: FIREBASE_PROJECT_ID, FIREBASE_CLIENT_EMAIL, FIREBASE_PRIVATE_KEY, FIREBASE_WEB_API_KEY, GEMINI_API_KEY
  - For multi-line private keys, store newlines as `\n` and the code will convert them to real newlines at runtime.
- If you need a local service account file, name it `service_account.json` but **do not** commit it — this file is listed in `.gitignore`.
  - If `service_account.json` already exists in your repository history, remove it with:

```
git rm --cached service_account.json
git commit -m "Remove service account from repo"
```
  - Rotate the key immediately in Firebase Console after accidentally committing it.
- For CI/production, use your platform's secret manager (GitHub Actions secrets, GCP Secret Manager, etc.).

How the code loads credentials:

- `services.secure_config.get_firebase_cred_dict()` prefers env vars, then falls back to a local `service_account.json` (if present).
- `services.secure_config.init_firestore_client()` initializes Firebase only if credentials are found and otherwise returns `None` so the app can run in demo mode.

If you want help wiring this to a cloud secret manager or CI pipeline, ask and I can provide a short example.

Quick helper: If you have a local `service_account.json`, use `tools/migrate_service_account_to_env.py` to print PowerShell commands that set the required environment variables (it will escape newlines for you). Do **not** commit the printed values to source control.
