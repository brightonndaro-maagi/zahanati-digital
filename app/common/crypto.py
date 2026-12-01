from cryptography.fernet import Fernet, InvalidToken, MultiFernet
from flask import current_app

from app.common.errors import APIError


def _fernet():
    keys = current_app.config.get("FILE_ENCRYPTION_KEYS") or []
    if not keys:
        raise APIError("File encryption is not configured on the server", 503)
    try:
        return MultiFernet([Fernet(k.encode()) for k in keys])
    except (ValueError, TypeError):
        current_app.logger.error("FILE_ENCRYPTION_KEYS contains an invalid Fernet key")
        raise APIError("File encryption is misconfigured on the server", 503)


def encrypt(data: bytes) -> bytes:
    return _fernet().encrypt(data)


def decrypt(token: bytes) -> bytes:
    try:
        return _fernet().decrypt(token)
    except InvalidToken:
        current_app.logger.error("Stored file could not be decrypted (wrong key or corrupted file)")
        raise APIError("The stored file could not be read", 500)


# ---------------- text columns (chat messages, clinical notes, medical records) ----------------
TOKEN_PREFIX = "gAAAAA"   # every Fernet token starts like this (version byte 0x80 + timestamp)


def encrypt_text(value: str) -> str:
    return encrypt(value.encode("utf-8")).decode("ascii")


def decrypt_text(value: str) -> str:
    """Values written before encryption was switched on are plain text and are returned unchanged
    (run `flask encrypt-health-data` once to encrypt them)."""
    if not value.startswith(TOKEN_PREFIX):
        return value
    return decrypt(value.encode("ascii")).decode("utf-8")
