"""Licence documents of pharmacies and doctors: uploaded by the owner, encrypted at rest, viewed by the admin."""
from flask import current_app

from app.common import storage
from app.common.audit import log_action
from app.common.errors import APIError
from app.common.timeutils import to_local, utcnow
from app.extensions import db
from app.models import LicenceDocument
from app.orders.services import detect_type


def _iso(dt):
    return to_local(dt).isoformat() if dt else None


def owner_summary(user):
    if user.role == "pharmacy" and user.pharmacy_profile:
        p = user.pharmacy_profile
        return {"user_id": user.id, "role": "pharmacy", "name": p.name, "license_number": p.license_number,
                "status": p.approval_status, "profile_id": p.id}
    if user.role == "doctor" and user.doctor_profile:
        d = user.doctor_profile
        number = next((c.license_number for c in d.credentials if c.credential_type == "license" and c.license_number), None)
        return {"user_id": user.id, "role": "doctor", "name": f"{d.first_name} {d.last_name}", "license_number": number,
                "status": d.verification_status, "council": d.council, "profile_id": d.id}
    return {"user_id": user.id, "role": user.role}


def document_dict(doc, with_owner=False):
    d = {"id": doc.id, "content_type": doc.content_type, "size_bytes": doc.size_bytes, "note": doc.note,
         "uploaded_at": _iso(doc.uploaded_at), "file_available": doc.deleted_at is None and doc.storage_key is not None}
    if with_owner:
        d["owner"] = owner_summary(doc.user)
    return d


def upload(user, file_storage, note=None):
    cfg = current_app.config
    active = LicenceDocument.query.filter_by(user_id=user.id, deleted_at=None).count()
    if active >= cfg["LICENCE_MAX_DOCUMENTS"]:
        raise APIError("You have uploaded the maximum number of licence documents. Remove an old one first.", 409)
    if file_storage is None or not file_storage.filename:
        raise APIError("Attach the licence as form field 'file'", 422, {"file": ["Required."]})
    limit = cfg["LICENCE_MAX_BYTES"]
    data = file_storage.stream.read(limit + 1)
    if len(data) > limit:
        raise APIError(f"The file is too large (maximum {limit // (1024 * 1024)} MB)", 413)
    if not data:
        raise APIError("The file is empty", 422)
    content_type = detect_type(data)
    if not content_type:
        raise APIError("Only PDF, JPG or PNG files are accepted", 422, {"file": ["Unsupported file type."]})
    note = " ".join((note or "").split())[:150] or None
    key = storage.save_encrypted(data)
    try:
        doc = LicenceDocument(user_id=user.id, storage_key=key, content_type=content_type, size_bytes=len(data),
                              note=note, uploaded_at=utcnow())
        db.session.add(doc)
        db.session.flush()
        log_action("licence.uploaded", user_id=user.id, entity_type="licence_document", entity_id=doc.id,
                   details={"content_type": content_type, "size_bytes": len(data)}, commit=False)
        db.session.commit()
    except Exception:
        db.session.rollback()
        storage.delete(key)
        raise
    return doc


def own(user, doc_id):
    doc = LicenceDocument.query.filter_by(id=doc_id, user_id=user.id, deleted_at=None).first()
    if not doc:
        raise APIError("Document not found", 404)
    return doc


def remove(user, doc):
    storage.delete(doc.storage_key)
    doc.deleted_at, doc.storage_key = utcnow(), None
    log_action("licence.removed", user_id=user.id, entity_type="licence_document", entity_id=doc.id, commit=False)
    db.session.commit()


def read_for_admin(admin, doc_id):
    doc = db.session.get(LicenceDocument, doc_id)
    if not doc or doc.deleted_at is not None or not doc.storage_key:
        raise APIError("Document not found", 404)
    data = storage.read_decrypted(doc.storage_key)
    log_action("licence.viewed", user_id=admin.id, entity_type="licence_document", entity_id=doc.id)
    return data, doc.content_type
