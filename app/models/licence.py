from app.extensions import db
from app.models.base import fk, utcnow, uuid_pk


class LicenceDocument(db.Model):
    """A scan/photo of a pharmacy or doctor licence uploaded for the admin's review (spec 1, 9).
    The file is encrypted on disk (storage_key); only the owner's metadata and the admin can see it."""
    __tablename__ = "licence_documents"
    id = uuid_pk()
    user_id = fk("users.id", nullable=False, index=True)
    storage_key = db.Column(db.String(80), unique=True)
    content_type = db.Column(db.String(30), nullable=False)
    size_bytes = db.Column(db.Integer, nullable=False)
    note = db.Column(db.String(150))
    uploaded_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    deleted_at = db.Column(db.DateTime(timezone=True))

    user = db.relationship("User")
