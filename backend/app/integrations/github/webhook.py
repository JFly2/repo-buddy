import hashlib, hmac
from app.config import settings

def verify_github_signature(body: bytes, signature_headers: str | None) -> bool:

    if signature_headers is None:
        return False

    secret = settings.GITHUB_WEBHOOK_SECRET

    if secret is None:
        return False

    secret_key = secret.encode()

    signature = "sha256=" + hmac.new(
       secret_key,
       body,
       hashlib.sha256
    ).hexdigest()

    is_valid = hmac.compare_digest(signature, signature_headers)

    return is_valid













