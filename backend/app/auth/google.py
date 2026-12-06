from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from app.core.config import settings


class GoogleSignInError(Exception):
    pass


def verify_google_credential(credential):
    if not settings.google_client_id:
        raise GoogleSignInError("Google sign-in is not set up on this server.")
    try:
        info = id_token.verify_oauth2_token(credential, google_requests.Request(), settings.google_client_id)
    except ValueError as error:
        raise GoogleSignInError("Google could not confirm this sign-in.") from error
    if not info.get("email_verified"):
        raise GoogleSignInError("This Google email is not verified.")
    return {"google_id": info["sub"], "email": info["email"].lower(), "full_name": info.get("name") or ""}
