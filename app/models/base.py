import uuid
from datetime import datetime, timezone
from sqlalchemy import Text, Uuid
from sqlalchemy.types import TypeDecorator
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


def uuid_pk():
    return db.Column(Uuid(as_uuid=False), primary_key=True, default=lambda: str(uuid.uuid4()))


def fk(target, **kw):
    return db.Column(Uuid(as_uuid=False), db.ForeignKey(target), **kw)


class TimestampMixin:
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class EncryptedText(TypeDecorator):
    """Text stored encrypted with Fernet (AES-128-CBC + HMAC) using FILE_ENCRYPTION_KEYS (spec 14: health data is
    encrypted at rest). The application reads and writes plain strings; the database only ever sees tokens.
    Encrypted columns cannot be searched or filtered in SQL."""
    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        from app.common.crypto import encrypt_text
        return encrypt_text(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        from app.common.crypto import decrypt_text
        return decrypt_text(value)
