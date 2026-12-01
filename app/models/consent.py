from app.extensions import db
from app.models.base import fk, utcnow, uuid_pk

CONSENT_KINDS = ("terms_privacy", "health_data")


class ConsentRecord(db.Model):
    """Proof that a user accepted a version of the terms/privacy notice, or gave explicit consent to the processing
    of health data (PDPA 2022: sensitive personal data needs prior consent). Withdrawal is recorded, never deleted."""
    __tablename__ = "consent_records"
    __table_args__ = (db.CheckConstraint("kind IN ('terms_privacy','health_data')", name="ck_consent_kind"),
                      db.Index("ix_consent_user_kind", "user_id", "kind"))
    id = uuid_pk()
    user_id = fk("users.id", nullable=False)
    kind = db.Column(db.String(20), nullable=False)
    version = db.Column(db.String(20), nullable=False)
    language = db.Column(db.String(2), nullable=False, default="sw")
    accepted_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    ip_address = db.Column(db.String(45))
    withdrawn_at = db.Column(db.DateTime(timezone=True))
