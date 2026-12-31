import base64
import hashlib
import hmac
import secrets

from cryptography.fernet import Fernet, InvalidToken

from app.core.config import get_settings


def get_encryption_key() -> bytes:
    configured = get_settings().secret_encryption_key
    if configured:
        return configured.encode()
    digest = hashlib.sha256(("dispatchlab:" + get_settings().api_key).encode()).digest()
    return base64.urlsafe_b64encode(digest)


def encrypt_secret(secret: str) -> str:
    return Fernet(get_encryption_key()).encrypt(secret.encode()).decode()


def decrypt_secret(token: str) -> str:
    try:
        return Fernet(get_encryption_key()).decrypt(token.encode()).decode()
    except InvalidToken as exc:
        raise ValueError("Endpoint secret cannot be decrypted") from exc


def generate_endpoint_secret() -> str:
    return "whsec_" + base64.b64encode(secrets.token_bytes(32)).decode()


def stable_payload_digest(raw_body: bytes) -> str:
    return hashlib.sha256(raw_body).hexdigest()


def constant_time_equal(left: str, right: str) -> bool:
    return hmac.compare_digest(left, right)
