"""Regression tests for the fixes made after the spec review (payments, refunds, HEDHI, prescriptions,
doctor badge, encryption of health data, licence documents)."""
import io
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import text

from app.extensions import db
from app.models import AuditLog, DoctorProfile, LicenceDocument, Payment, Refund
from app.prescriptions.services import _matches
from tests.conftest import past
from tests.test_consultations import CN, chat  # noqa: F401  (chat is a fixture)
from tests.test_orders import OR, PDF, PNG, place, shop, stored_files, upload  # noqa: F401  (shop is a fixture)
from tests.test_payments import callback, pay, stock

LIC, AD, HD = "/api/v1/licences", "/api/v1/admin", "/api/v1/hedhi"


def _time_out_payment(app, oid):
    db.session.expire_all()
    p = Payment.query.filter_by(order_id=oid, status="pending").one()
    p.created_at = past(60 * 31)
    db.session.commit()
    assert app.test_cli_runner().invoke(args=["expire-payments"]).exit_code == 0
    return p.provider_ref


# ---------------- payments ----------------
def test_late_success_after_the_customer_paid_again_is_refunded_not_applied_twice(client, shop, new_patient, app):
    hp, _ = new_patient()
    oid = place(client, hp, (shop["para"], 2))["id"]
    assert pay(client, hp, oid).status_code == 200
    ref_a = _time_out_payment(app, oid)                       # attempt A timed out, stock released
    assert pay(client, hp, oid).status_code == 200            # attempt B in progress
    db.session.expire_all()
    ref_b = Payment.query.filter_by(order_id=oid, status="pending").one().provider_ref
    r = callback(client, ref_a)                               # ...and then A's money arrives
    assert r.status_code == 200 and r.get_json()["data"]["changed"] is True
    db.session.expire_all()
    a = Payment.query.filter_by(provider_ref=ref_a).one()
    assert a.status == "failed" and a.paid_at is not None     # money received, not applied to the order
    assert Refund.query.filter_by(payment_id=a.id).one().amount_tzs == 3000
    assert callback(client, ref_a).get_json()["data"]["changed"] is False   # repeat delivery: nothing new
    assert Refund.query.count() == 1
    assert stock(shop["para"]) == 98                          # only B holds stock
    assert callback(client, ref_b).status_code == 200
    d = client.get(f"{OR}/{oid}", headers=hp).get_json()["data"]
    assert d["payment_status"] == "paid" and d["status"] == "new"
    # a full refund of B is the whole of B: A's refund does not reduce it
    r = client.post(f"{OR}/{oid}/refund", headers=shop["h"], json={"reason": "Customer changed mind"})
    assert r.status_code == 200, r.get_json()
    assert sorted(x["amount_tzs"] for x in r.get_json()["data"]["refunds"]) == [3000, 3000]
    assert r.get_json()["data"]["status"] == "cancelled" and stock(shop["para"]) == 100


def test_late_success_without_stock_closes_the_order(client, shop, new_patient, app):
    hp, _ = new_patient()
    oid = place(client, hp, (shop["para"], 2))["id"]
    pay(client, hp, oid)
    ref = _time_out_payment(app, oid)
    client.patch(f"/api/v1/pharmacies/me/medicines/{shop['para']}", headers=shop["h"], json={"stock_quantity": 0})
    assert callback(client, ref).status_code == 200
    d = client.get(f"{OR}/{oid}", headers=hp).get_json()["data"]
    assert d["status"] == "cancelled" and d["payable"] is False and d["refunds"][0]["amount_tzs"] == 3000
    assert pay(client, hp, oid).status_code == 409            # cannot be paid a second time
    assert callback(client, ref).get_json()["data"]["changed"] is False


# ---------------- HEDHI ----------------
def test_hedhi_access_is_audited_without_content(client, new_patient):
    h, _ = new_patient()
    r = client.post(f"{HD}/cycles", headers=h, json={"start_date": "2026-02-01", "notes": "siri kabisa"})
    eid = r.get_json()["data"]["id"]
    client.get(f"{HD}/cycles", headers=h)
    client.get(f"{HD}/cycles/{eid}", headers=h)
    client.get(f"{HD}/insights", headers=h)
    actions = [a.action for a in AuditLog.query.filter(AuditLog.action.like("hedhi.%")).all()]
    for expected in ("hedhi.created", "hedhi.viewed", "hedhi.insights_viewed"):
        assert expected in actions, actions
    for a in AuditLog.query.filter(AuditLog.action.like("hedhi.%")).all():
        assert "siri" not in str(a.details) and "2026" not in str(a.details)


def test_hedhi_uses_the_tanzanian_date_and_refuses_future_end_on_update(client, new_patient):
    h, _ = new_patient()
    today_tz = datetime.now(ZoneInfo("Africa/Dar_es_Salaam")).date()
    r = client.post(f"{HD}/cycles", headers=h, json={"start_date": today_tz.isoformat()})
    assert r.status_code == 201, r.get_json()                 # "today" in Tanzania is never "in the future"
    eid = r.get_json()["data"]["id"]
    future = (today_tz + timedelta(days=2)).isoformat()       # a 3-day period, but it has not happened yet
    assert client.patch(f"{HD}/cycles/{eid}", headers=h, json={"end_date": future}).status_code == 422
    assert client.patch(f"{HD}/cycles/{eid}", headers=h, json={"end_date": today_tz.isoformat()}).status_code == 200


# ---------------- prescriptions ----------------
def test_prescription_lines_match_whole_words_only():
    assert _matches("Amoxicillin", "Amoxicillin 500mg", None)
    assert _matches("amoxicillin 500MG", "Amoxicillin 500mg", None)
    assert _matches("Amoxicillin 500mg capsules", "Amoxicillin 500mg", None)
    assert _matches("Paracetamol", "Panadol", "Paracetamol")
    assert not _matches("Iron", "Ironorm tablets", None)
    assert not _matches("Amoxicillin 50mg", "Amoxicillin 500mg", None)
    assert not _matches("Amoxicillin 250mg", "Amoxicillin 500mg", None)


def test_missing_prescription_file_gives_404_not_500(client, shop, new_patient, app):
    hp, _ = new_patient()
    oid = place(client, hp, (shop["amox"], 1))["id"]
    assert upload(client, hp, oid).status_code == 200
    for f in stored_files(app):
        f.unlink()
    assert client.get(f"{OR}/{oid}/prescription", headers=shop["h"]).status_code == 404


# ---------------- doctor badge ----------------
def test_verified_doctor_who_changes_name_loses_badge_until_reverified(client, new_doctor, new_patient, admin_headers):
    hd, did = new_doctor()
    hp, _ = new_patient()
    assert client.get(f"/api/v1/doctors/{did}", headers=hp).status_code == 200
    assert client.patch("/api/v1/doctors/me", headers=hd, json={"bio": "Daktari wa watoto"}).status_code == 200
    assert db.session.get(DoctorProfile, did).verification_status == "verified"      # other edits keep the badge
    assert client.patch("/api/v1/doctors/me", headers=hd, json={"first_name": "Famous"}).status_code == 200
    db.session.expire_all()
    assert db.session.get(DoctorProfile, did).verification_status == "pending"
    assert client.get(f"/api/v1/doctors/{did}", headers=hp).status_code == 404
    assert client.post(f"{AD}/doctors/{did}/verify", headers=admin_headers, json={"verified_name": "Famous Mushi"}).status_code == 200


# ---------------- health data encrypted at rest ----------------
def test_chat_and_clinical_notes_are_encrypted_at_rest(client, chat):  # noqa: F811
    client.post(f"{CN}/{chat['cid']}/messages", headers=chat["hd"], json={"body": "Kunywa maji mengi sana"})
    client.patch(f"{CN}/{chat['cid']}/clinical", headers=chat["hd"], json={"diagnosis": "Tension headache"})
    raw = [r[0] for r in db.session.execute(text("SELECT body FROM consultation_messages")).all()]
    assert raw and all(v.startswith("gAAAAA") for v in raw)
    assert not any("maumivu" in v or "maji" in v for v in raw)
    raw_dx = db.session.execute(text("SELECT diagnosis FROM consultations")).scalar()
    assert raw_dx.startswith("gAAAAA") and "Tension" not in raw_dx
    msgs = client.get(f"{CN}/{chat['cid']}/messages", headers=chat["hp"]).get_json()["data"]
    assert any(m["body"] == "Kunywa maji mengi sana" for m in msgs)
    assert client.get(f"{CN}/{chat['cid']}", headers=chat["hp"]).get_json()["data"]["diagnosis"] == "Tension headache"


def test_plain_text_written_before_encryption_is_still_readable_and_can_be_encrypted(client, chat, app):  # noqa: F811
    db.session.execute(text("UPDATE consultation_messages SET body = 'old plain message'"))
    db.session.commit()
    msgs = client.get(f"{CN}/{chat['cid']}/messages", headers=chat["hp"]).get_json()["data"]
    assert msgs[0]["body"] == "old plain message"
    out = app.test_cli_runner().invoke(args=["encrypt-health-data"])
    assert out.exit_code == 0 and "Encrypted 1 value(s)." in out.output, out.output
    assert db.session.execute(text("SELECT body FROM consultation_messages")).scalar().startswith("gAAAAA")


# ---------------- licence documents ----------------
def _lic(client, h, data=PDF, name="leseni.pdf", **form):
    return client.post(f"{LIC}/me", headers=h, data={"file": (io.BytesIO(data), name), **form}, content_type="multipart/form-data")


def test_licence_upload_and_admin_review(client, app, new_pharmacy, new_doctor, new_patient, admin_headers):
    hph, pid = new_pharmacy(approved=False)                    # pending pharmacies can upload
    hd, did = new_doctor(verified=False)
    hp, _ = new_patient()
    r = _lic(client, hph, note="Leseni ya TMDA 2026")
    assert r.status_code == 201, r.get_json()
    doc = r.get_json()["data"]
    assert doc["content_type"] == "application/pdf" and doc["note"] == "Leseni ya TMDA 2026"
    assert _lic(client, hd, PNG, "lic.png").status_code == 201
    assert _lic(client, hp).status_code == 403                                        # patients have no licence
    assert _lic(client, hph, b"MZ\x90\x00 not a document", "x.exe").status_code == 422
    assert client.post(f"{LIC}/me", headers=hph, data={}, content_type="multipart/form-data").status_code == 422
    for f in stored_files(app):                                                        # encrypted on disk
        assert b"%PDF" not in f.read_bytes() and b"png-body-secret" not in f.read_bytes()
    assert len(client.get(f"{LIC}/me", headers=hph).get_json()["data"]) == 1
    # admin
    assert client.get(f"{AD}/licences", headers=hph).status_code == 403
    listing = client.get(f"{AD}/licences?role=pharmacy", headers=admin_headers).get_json()
    assert listing["meta"]["total"] == 1
    owner = listing["data"][0]["owner"]
    assert owner["role"] == "pharmacy" and owner["status"] == "pending" and owner["profile_id"] == pid
    assert client.get(f"{AD}/licences?role=nurse", headers=admin_headers).status_code == 422
    f = client.get(f"{AD}/licences/{doc['id']}/file", headers=admin_headers)
    assert f.status_code == 200 and f.data == PDF and f.mimetype == "application/pdf"
    assert AuditLog.query.filter_by(action="licence.viewed", entity_id=doc["id"]).count() == 1
    assert client.get(f"{AD}/licences/{doc['id']}/file", headers=hph).status_code == 403
    # only the owner can remove it; afterwards the admin no longer sees it
    assert client.delete(f"{LIC}/me/{doc['id']}", headers=hd).status_code == 404
    assert client.delete(f"{LIC}/me/{doc['id']}", headers=hph).status_code == 200
    assert client.get(f"{AD}/licences/{doc['id']}/file", headers=admin_headers).status_code == 404
    assert LicenceDocument.query.filter(LicenceDocument.deleted_at.is_(None)).count() == 1


def test_licence_document_limit(client, app, new_pharmacy):
    h, _ = new_pharmacy()
    app.config["LICENCE_MAX_DOCUMENTS"] = 2
    assert _lic(client, h).status_code == 201 and _lic(client, h).status_code == 201
    assert _lic(client, h).status_code == 409

