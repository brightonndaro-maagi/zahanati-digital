from flask import Blueprint, Response, request

from app.common.decorators import current_user, roles_required
from app.common.errors import APIError
from app.common.responses import success
from app.common.validators import uuid_arg
from app.extensions import limiter
from app.licences import services
from app.models import LicenceDocument, User

bp = Blueprint("licences", __name__)              # /api/v1/licences  (doctors and pharmacies)
admin_bp = Blueprint("admin_licences", __name__)  # /api/v1/admin/licences
EXT = {"application/pdf": "pdf", "image/jpeg": "jpg", "image/png": "png"}


@bp.post("/me")
@roles_required("doctor", "pharmacy")
@limiter.limit("20 per hour")
def upload_licence():
    """Upload a scan or photo of your licence for the administrator (multipart/form-data, field 'file';
    PDF, JPG or PNG up to 5 MB; optional form field 'note'). Allowed while your account is still pending.
    The file is encrypted and only administrators can open it.
    ---
    tags: [Licences]
    security: [{Bearer: []}]
    consumes: [multipart/form-data]
    parameters:
      - in: formData
        name: file
        type: file
        required: true
      - in: formData
        name: note
        type: string
        required: false
    responses:
      201: {description: Uploaded}
      409: {description: Too many documents}
      413: {description: File larger than 5 MB}
      422: {description: Missing file, or not a PDF/JPG/PNG}
    """
    doc = services.upload(current_user(), request.files.get("file"), request.form.get("note"))
    return success(services.document_dict(doc), "Licence document uploaded", 201)


@bp.get("/me")
@roles_required("doctor", "pharmacy")
def my_licences():
    """My uploaded licence documents (metadata only).
    ---
    tags: [Licences]
    security: [{Bearer: []}]
    responses:
      200: {description: List of documents}
    """
    docs = (LicenceDocument.query.filter_by(user_id=current_user().id, deleted_at=None)
            .order_by(LicenceDocument.uploaded_at.desc()).all())
    return success([services.document_dict(d) for d in docs])


@bp.delete("/me/<uid:doc_id>")
@roles_required("doctor", "pharmacy")
def remove_licence(doc_id):
    """Remove one of my licence documents (for example a wrong or blurred upload). The file is deleted from disk.
    ---
    tags: [Licences]
    security: [{Bearer: []}]
    responses:
      200: {description: Removed}
      404: {description: Not found}
    """
    services.remove(current_user(), services.own(current_user(), doc_id))
    return success(message="Licence document removed")


@admin_bp.get("/licences")
@roles_required("admin")
def admin_list_licences():
    """Admin: uploaded licence documents of pharmacies and doctors, newest first, with the owner's name, licence number
    and review status. Filters: role (doctor|pharmacy), user_id, page, per_page.
    ---
    tags: [Admin]
    security: [{Bearer: []}]
    responses:
      200: {description: Paginated documents}
      422: {description: Invalid filter}
    """
    a = request.args
    q = LicenceDocument.query.join(User, LicenceDocument.user_id == User.id).filter(LicenceDocument.deleted_at.is_(None))
    role = a.get("role")
    if role:
        if role not in ("doctor", "pharmacy"):
            raise APIError("role must be 'doctor' or 'pharmacy'", 422)
        q = q.filter(User.role == role)
    user_id = uuid_arg(a.get("user_id"), "user_id")
    if user_id:
        q = q.filter(LicenceDocument.user_id == user_id)
    per_page = max(1, min(a.get("per_page", 20, int), 100))
    p = q.order_by(LicenceDocument.uploaded_at.desc()).paginate(page=max(1, a.get("page", 1, int)), per_page=per_page, error_out=False)
    return success([services.document_dict(d, with_owner=True) for d in p.items],
                   meta={"page": p.page, "per_page": p.per_page, "total": p.total, "pages": p.pages})


@admin_bp.get("/licences/<uid:doc_id>/file")
@roles_required("admin")
def admin_open_licence(doc_id):
    """Admin: open a licence document (decrypted on the fly; every view is written to the audit log).
    ---
    tags: [Admin]
    security: [{Bearer: []}]
    produces: [application/pdf, image/jpeg, image/png]
    responses:
      200: {description: The file}
      404: {description: Not found}
    """
    data, content_type = services.read_for_admin(current_user(), doc_id)
    return Response(data, mimetype=content_type, headers={
        "Content-Disposition": f'inline; filename="licence.{EXT[content_type]}"',
        "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})
