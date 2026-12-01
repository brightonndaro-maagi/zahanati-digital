"""Terms/privacy acceptance and explicit health-data consent (PDPA 2022), and doctor verification by register name."""
import pytest

from app.models import AuditLog, ConsentRecord

LG, HD, CN = "/api/v1/legal", "/api/v1/hedhi", "/api/v1/consultations"


@pytest.fixture()
def consent_on(app):
    app.config["LEGAL_CONSENT_REQUIRED"] = True
    return app.config["LEGAL_VERSION"]


def test_documents_are_public_in_both_languages(client):
    sw = client.get(LG).get_json()["data"]
    assert sw["version"] and [d["kind"] for d in sw["documents"]] == ["terms_privacy", "health_data"]
    assert "112" in sw["documents"][0]["text"] and "RASIMU" in sw["documents"][0]["text"]
    en = client.get(f"{LG}?lang=en").get_json()["data"]
    assert en["language"] == "en" and "DRAFT" in en["documents"][1]["text"]


def test_health_features_need_consent_then_work(client, new_patient, new_doctor, consent_on):
    hp, _ = new_patient()
    _, did = new_doctor()
    blocked = client.post(f"{HD}/cycles", headers=hp, json={"start_date": "2026-02-01"})
    assert blocked.status_code == 403 and blocked.get_json()["errors"]["consent_required"] == ["terms_privacy", "health_data"]
    assert client.post(CN, headers=hp, json={"doctor_id": did, "message": "Habari daktari"}).status_code == 403
    assert client.get(f"{LG}/consents/me", headers=hp).get_json()["data"]["missing"] == ["terms_privacy", "health_data"]
    # an outdated version is refused
    assert client.post(f"{LG}/consents", headers=hp, json={"kinds": ["terms_privacy"], "version": "1999-01-01"}).status_code == 409
    assert client.post(f"{LG}/consents", headers=hp, json={"kinds": ["something"], "version": consent_on}).status_code == 422
    r = client.post(f"{LG}/consents", headers=hp, json={"kinds": ["terms_privacy", "health_data"], "version": consent_on})
    assert r.status_code == 200 and r.get_json()["data"]["missing"] == []
    client.post(f"{LG}/consents", headers=hp, json={"kinds": ["terms_privacy"], "version": consent_on})   # idempotent
    assert ConsentRecord.query.count() == 2 and AuditLog.query.filter_by(action="consent.given").count() == 2
    assert client.post(f"{HD}/cycles", headers=hp, json={"start_date": "2026-02-01"}).status_code == 201
    assert client.post(CN, headers=hp, json={"doctor_id": did, "message": "Habari daktari"}).status_code == 201


def test_withdrawing_health_consent_stops_features_but_not_data_rights(client, new_patient, consent_on):
    hp, _ = new_patient()
    client.post(f"{LG}/consents", headers=hp, json={"kinds": ["terms_privacy", "health_data"], "version": consent_on})
    assert client.post(f"{HD}/cycles", headers=hp, json={"start_date": "2026-02-01"}).status_code == 201
    assert client.delete(f"{LG}/consents/health_data", headers=hp).status_code == 200
    assert client.delete(f"{LG}/consents/health_data", headers=hp).status_code == 404
    assert client.delete(f"{LG}/consents/nonsense", headers=hp).status_code == 404
    assert client.post(f"{HD}/cycles", headers=hp, json={"start_date": "2026-03-01"}).status_code == 403
    assert len(client.get(f"{HD}/export", headers=hp).get_json()["data"]["entries"]) == 1   # access stays
    assert client.delete(HD, headers=hp).status_code == 200                                  # deletion stays
    assert ConsentRecord.query.filter(ConsentRecord.withdrawn_at.isnot(None)).count() == 1  # proof is kept


def test_login_tells_the_app_what_is_missing(app, client, consent_on):
    from tests.conftest import sms_code
    phone = "+255719000111"
    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    d = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "code": sms_code(app, phone), "full_name": "Asha Juma"}).get_json()["data"]
    assert d["consents_needed"] == ["terms_privacy", "health_data"] and d["legal_version"] == consent_on


def test_staff_are_not_blocked_by_patient_consent(client, new_doctor, consent_on):
    hd, _ = new_doctor()
    assert client.get(f"{LG}/consents/me", headers=hd).get_json()["data"]["missing"] == []


def test_doctor_verification_requires_the_register_name(client, new_doctor, new_patient, admin_headers):
    _, did = new_doctor(verified=False)
    assert client.post(f"/api/v1/admin/doctors/{did}/verify", headers=admin_headers).status_code == 422
    assert client.post(f"/api/v1/admin/doctors/{did}/verify", headers=admin_headers, json={"verified_name": "  "}).status_code == 422
    r = client.post(f"/api/v1/admin/doctors/{did}/verify", headers=admin_headers, json={"verified_name": "Neema A. Mushi"})
    assert r.status_code == 200
    hp, _ = new_patient()
    d = client.get(f"/api/v1/doctors/{did}", headers=hp).get_json()["data"]
    assert d["verified_badge"] is True and d["registered_name"] == "Neema A. Mushi"
