"""Terms/privacy acceptance and explicit consent for health data (PDPA 2022). Texts live in app/legal/texts/."""
from functools import wraps
from pathlib import Path

from flask import current_app, g, request

from app.common.audit import log_action
from app.common.errors import APIError
from app.common.timeutils import to_local, utcnow
from app.extensions import db
from app.models import CONSENT_KINDS, ConsentRecord

TEXTS = Path(__file__).resolve().parent / "texts"
TITLES = {"terms_privacy": {"sw": "Masharti ya matumizi na sera ya faragha", "en": "Terms of use and privacy notice"},
          "health_data": {"sw": "Ridhaa ya kuchakata taarifa za afya", "en": "Consent to process health information"}}
# what each consent unlocks for a patient (shown to the client app)
NEEDED_FOR = {"terms_privacy": ["orders", "consultations", "hedhi", "medical_records"],
              "health_data": ["consultations", "hedhi", "medical_records", "prescription_upload"]}


def version():
    return current_app.config["LEGAL_VERSION"]


def text(kind, lang):
    path = TEXTS / f"{kind}_{'en' if lang == 'en' else 'sw'}.md"
    return path.read_text(encoding="utf-8")


def _active(user, kind):
    return (ConsentRecord.query.filter_by(user_id=user.id, kind=kind, version=version(), withdrawn_at=None)
            .order_by(ConsentRecord.accepted_at.desc()).first())


def status(user):
    out = {}
    for kind in CONSENT_KINDS:
        rec = _active(user, kind)
        out[kind] = {"accepted": rec is not None, "version": version(),
                     "accepted_at": to_local(rec.accepted_at).isoformat() if rec else None}
    return out


def missing(user):
    if user.role != "patient":
        return []
    return [k for k in CONSENT_KINDS if _active(user, k) is None]


def accept(user, kinds, accepted_version, lang):
    if accepted_version != version():
        raise APIError("These terms have changed. Please read the latest version and accept it.", 409, {"version": [version()]})
    for kind in kinds:
        if _active(user, kind) is None:
            db.session.add(ConsentRecord(user_id=user.id, kind=kind, version=version(), language=lang,
                                         accepted_at=utcnow(), ip_address=request.remote_addr))
            log_action("consent.given", user_id=user.id, entity_type="user", entity_id=user.id,
                       details={"kind": kind, "version": version()}, commit=False)
    db.session.commit()


def withdraw(user, kind):
    rows = ConsentRecord.query.filter_by(user_id=user.id, kind=kind, withdrawn_at=None).all()
    if not rows:
        raise APIError("There is no consent to withdraw", 404)
    now = utcnow()
    for r in rows:
        r.withdrawn_at = now
    log_action("consent.withdrawn", user_id=user.id, entity_type="user", entity_id=user.id, details={"kind": kind}, commit=False)
    db.session.commit()


def consent_required(*kinds):
    """Patients must have accepted the current terms (and, for health features, given health-data consent).
    Place it UNDER @roles_required(...). Switched off with LEGAL_CONSENT_REQUIRED=false."""
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            user = g.current_user
            if current_app.config["LEGAL_CONSENT_REQUIRED"] and user.role == "patient":
                lacking = [k for k in kinds if _active(user, k) is None]
                if lacking:
                    raise APIError("Please accept the terms and give consent before using this service", 403,
                                   {"consent_required": lacking, "version": [version()]})
            return fn(*a, **kw)
        return wrapper
    return deco
