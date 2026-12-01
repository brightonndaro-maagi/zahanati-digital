from flask import Blueprint, request
from marshmallow import EXCLUDE, Schema, fields, validate

from app.common.decorators import current_user, roles_required
from app.common.errors import APIError
from app.common.i18n import get_lang
from app.common.responses import success
from app.legal import services
from app.models import CONSENT_KINDS

bp = Blueprint("legal", __name__)


class AcceptSchema(Schema):
    class Meta:
        unknown = EXCLUDE
    kinds = fields.List(fields.String(validate=validate.OneOf(CONSENT_KINDS)), required=True, validate=validate.Length(min=1, max=2))
    version = fields.String(required=True, validate=validate.Length(min=1, max=20))


@bp.get("")
def legal_documents():
    """The current terms of use / privacy notice and the health-data consent text (Kiswahili or English), with their
    version. Public, so they can be read before signing up.
    ---
    tags: [Legal]
    responses:
      200: {description: Documents and current version}
    """
    lang = get_lang(default="sw")
    return success({"version": services.version(), "language": lang, "documents": [
        {"kind": k, "title": services.TITLES[k][lang if lang in ("sw", "en") else "sw"], "text": services.text(k, lang),
         "needed_for": services.NEEDED_FOR[k]} for k in CONSENT_KINDS]})


@bp.get("/consents/me")
@roles_required()
def my_consents():
    """Which documents I have accepted (current version) and which are still needed.
    ---
    tags: [Legal]
    security: [{Bearer: []}]
    responses:
      200: {description: Consent status}
    """
    user = current_user()
    return success({"consents": services.status(user), "missing": services.missing(user), "version": services.version()})


@bp.post("/consents")
@roles_required()
def accept_consents():
    """Accept the terms/privacy notice and/or give explicit consent to the processing of health data.
    Send the version you showed the user; an outdated version is refused.
    ---
    tags: [Legal]
    security: [{Bearer: []}]
    responses:
      200: {description: Recorded}
      409: {description: The documents changed; show the new version}
      422: {description: Validation failed}
    """
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise APIError("Request body must be a JSON object", 400)
    data = AcceptSchema().load(body)
    user = current_user()
    services.accept(user, sorted(set(data["kinds"])), data["version"], get_lang(default=user.language or "sw"))
    return success({"consents": services.status(user), "missing": services.missing(user)}, "Thank you. Your consent has been recorded.")


@bp.delete("/consents/<kind>")
@roles_required()
def withdraw_consent(kind):
    """Withdraw a consent (terms_privacy or health_data). Health features stop until it is given again; your data stays
    yours to export or delete (HEDHI export/delete keep working).
    ---
    tags: [Legal]
    security: [{Bearer: []}]
    responses:
      200: {description: Withdrawn}
      404: {description: No such consent}
    """
    if kind not in CONSENT_KINDS:
        raise APIError("There is no consent to withdraw", 404)
    user = current_user()
    services.withdraw(user, kind)
    return success({"consents": services.status(user), "missing": services.missing(user)}, "Consent withdrawn")
