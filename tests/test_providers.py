"""Real provider adapters (AzamPay payments, Beem SMS) tested against a fake HTTP layer: no network is used."""
import pytest
import requests

from app.extensions import db
from app.models import Notification, OtpCode, Payment
from tests.test_orders import OR, place, shop  # noqa: F401  (shop is a fixture)
from tests.test_payments import stock

TOKEN = "cb-token-" + "x" * 30
AZ = f"/api/v1/payments/azampay/callback/{TOKEN}"


class FakeResponse:
    def __init__(self, status=200, body=None):
        self.status_code, self._body = status, body
        self.content = b"x" if body is not None else b""

    def json(self):
        if self._body is None:
            raise ValueError("no body")
        return self._body


class FakeHTTP:
    """Records every POST and answers from a queue per URL suffix (the last answer repeats)."""
    def __init__(self, answers):
        self.answers, self.calls = answers, []

    def __call__(self, url, json=None, headers=None, auth=None, timeout=None):
        self.calls.append({"url": url, "json": json, "headers": headers or {}, "auth": auth})
        for suffix, queue in self.answers.items():
            if url.endswith(suffix):
                return queue.pop(0) if len(queue) > 1 else queue[0]
        raise AssertionError(f"unexpected URL {url}")

    def to(self, suffix):
        return [c for c in self.calls if c["url"].endswith(suffix)]


TOKEN_OK = FakeResponse(200, {"data": {"accessToken": "TKN-1", "expire": "2099-01-01T00:00:00Z"}, "success": True, "statusCode": 200})
CHECKOUT_OK = FakeResponse(200, {"success": True, "transactionId": "AZ-123", "message": "Request in progress"})


@pytest.fixture()
def azampay(app, monkeypatch):
    app.config.update(PAYMENT_PROVIDER="azampay", AZAMPAY_APP_NAME="zahanati", AZAMPAY_CLIENT_ID="cid", AZAMPAY_CLIENT_SECRET="secret",
                      AZAMPAY_CALLBACK_TOKEN=TOKEN, AZAMPAY_ENV="sandbox")
    app.extensions.pop("azampay_token", None)
    http = FakeHTTP({"/AppRegistration/GenerateToken": [TOKEN_OK], "/azampay/mno/checkout": [CHECKOUT_OK]})
    monkeypatch.setattr(requests, "post", http)
    return http


def az_callback(client, ref, status="success", amount="3000", token=TOKEN, **extra):
    return client.post(f"/api/v1/payments/azampay/callback/{token}",
                       json={"utilityref": ref, "transactionstatus": status, "amount": amount, "msisdn": "255712000000",
                             "operator": "Mpesa", "reference": "AZM-1", "message": "done", **extra})


def _payment(oid):
    db.session.expire_all()
    return Payment.query.filter_by(order_id=oid).order_by(Payment.created_at.desc()).first()


# ---------------- AzamPay ----------------
def test_azampay_checkout_request_and_paid_callback(client, shop, new_patient, azampay):
    hp, _ = new_patient()
    oid = place(client, hp, (shop["para"], 2))["id"]
    r = client.post(f"{OR}/{oid}/pay", headers=hp, json={"network": "mpesa", "phone": "0754123456"})
    assert r.status_code == 200, r.get_json()
    p = _payment(oid)
    assert p.provider == "azampay" and p.provider_ref == p.id and p.status == "pending" and stock(shop["para"]) == 98
    tok = azampay.to("/AppRegistration/GenerateToken")[0]
    assert tok["url"] == "https://authenticator-sandbox.azampay.co.tz/AppRegistration/GenerateToken"
    assert tok["json"] == {"appName": "zahanati", "clientId": "cid", "clientSecret": "secret"}
    call = azampay.to("/azampay/mno/checkout")[0]
    assert call["url"] == "https://sandbox.azampay.co.tz/azampay/mno/checkout"
    assert call["headers"]["Authorization"] == "Bearer TKN-1"
    assert {k: call["json"][k] for k in ("accountNumber", "amount", "currency", "externalId", "provider")} == {
        "accountNumber": "255754123456", "amount": "3000", "currency": "TZS", "externalId": p.id, "provider": "Mpesa"}
    # result from AzamPay
    r = az_callback(client, p.id)
    assert r.status_code == 200 and r.get_json()["data"]["status"] == "paid" and r.get_json()["data"]["changed"] is True
    assert client.get(f"{OR}/{oid}", headers=hp).get_json()["data"]["payment_status"] == "paid"
    assert az_callback(client, p.id).get_json()["data"]["changed"] is False          # duplicate delivery
    assert Notification.query.filter_by(type="payment.received").count() == 1
    assert az_callback(client, p.id, status="failure").status_code == 409            # conflicting outcome


def test_azampay_callback_protection(client, shop, new_patient, azampay, app):
    hp, _ = new_patient()
    oid = place(client, hp, (shop["para"], 2))["id"]
    client.post(f"{OR}/{oid}/pay", headers=hp, json={"network": "tigopesa"})
    p = _payment(oid)
    assert azampay.to("/azampay/mno/checkout")[0]["json"]["provider"] == "Tigo"      # Mixx by Yas is "Tigo" at AzamPay
    assert az_callback(client, p.id, token="wrong-token-" + "y" * 30).status_code == 401
    assert az_callback(client, p.id, amount="1").status_code == 422                  # amount must match
    assert az_callback(client, "unknown-ref").status_code == 404
    assert client.post(AZ, data="not json", content_type="text/plain").status_code == 400
    assert client.post(AZ, json={"transactionstatus": "success"}).status_code == 422
    app.config["AZAMPAY_CALLBACK_PASSWORD"] = "cb-pass"
    assert az_callback(client, p.id).status_code == 401                              # password required now
    app.config["AZAMPAY_CALLBACK_IPS"] = ["10.9.9.9"]
    assert az_callback(client, p.id, password="cb-pass").status_code == 401          # not from AzamPay's address
    app.config["AZAMPAY_CALLBACK_IPS"] = []
    assert _payment(oid).status == "pending"
    r = az_callback(client, p.id, status="failure", password="cb-pass", message="Insufficient balance")
    assert r.status_code == 200 and _payment(oid).status == "failed" and stock(shop["para"]) == 100
    assert _payment(oid).failure_reason == "Insufficient balance"


def test_azampay_token_is_cached_and_renewed_on_401(client, shop, new_patient, azampay):
    hp, _ = new_patient()
    for _ in range(2):
        oid = place(client, hp, (shop["para"], 1))["id"]
        assert client.post(f"{OR}/{oid}/pay", headers=hp, json={"network": "mpesa"}).status_code == 200
    assert len(azampay.to("/AppRegistration/GenerateToken")) == 1                     # cached between payments
    azampay.answers["/azampay/mno/checkout"] = [FakeResponse(401, {"message": "token expired"}), CHECKOUT_OK]
    oid = place(client, hp, (shop["para"], 1))["id"]
    assert client.post(f"{OR}/{oid}/pay", headers=hp, json={"network": "mpesa"}).status_code == 200
    assert len(azampay.to("/AppRegistration/GenerateToken")) == 2                     # renewed once, then retried


def test_azampay_refusal_releases_stock(client, shop, new_patient, azampay):
    hp, _ = new_patient()
    azampay.answers["/azampay/mno/checkout"] = [FakeResponse(400, {"success": False, "message": "Invalid account number"})]
    oid = place(client, hp, (shop["para"], 3))["id"]
    r = client.post(f"{OR}/{oid}/pay", headers=hp, json={"network": "mpesa"})
    assert r.status_code == 503
    assert _payment(oid).status == "failed" and stock(shop["para"]) == 100
    assert client.get(f"{OR}/{oid}", headers=hp).get_json()["data"]["payable"] is True    # the customer can try again


def test_azampay_missing_credentials_fail_safely(client, shop, new_patient, azampay, app):
    app.config["AZAMPAY_CLIENT_SECRET"] = None
    hp, _ = new_patient()
    oid = place(client, hp, (shop["para"], 1))["id"]
    assert client.post(f"{OR}/{oid}/pay", headers=hp, json={"network": "mpesa"}).status_code == 503
    assert stock(shop["para"]) == 100 and azampay.calls == []


def test_production_refuses_to_start_without_azampay_settings(monkeypatch):
    from app import create_app
    from config import TestingConfig
    monkeypatch.setattr(TestingConfig, "TESTING", False)
    monkeypatch.setattr(TestingConfig, "PAYMENT_CALLBACK_SECRET", "z" * 32)
    monkeypatch.setattr(TestingConfig, "PAYMENT_PROVIDER", "azampay")
    monkeypatch.setattr(TestingConfig, "AZAMPAY_CLIENT_ID", None)
    with pytest.raises(RuntimeError, match="AZAMPAY_CLIENT_ID"):
        create_app("testing")


# ---------------- Beem SMS ----------------
@pytest.fixture()
def beem(app, monkeypatch):
    app.config.update(SMS_PROVIDER="beem", BEEM_API_KEY="key", BEEM_SECRET_KEY="sec", BEEM_SOURCE_ADDR="ZAHANATI")
    http = FakeHTTP({"/v1/send": [FakeResponse(200, {"successful": True, "request_id": 42, "code": 100, "message": "Message Submitted Successfully",
                                                     "valid": 1, "invalid": 0, "duplicates": 0})]})
    monkeypatch.setattr(requests, "post", http)
    return http


def test_beem_sends_the_otp(client, beem):
    assert client.post("/api/v1/auth/otp/request", json={"phone": "0712345678"}).status_code == 200
    call = beem.calls[0]
    assert call["url"] == "https://apisms.beem.africa/v1/send" and call["auth"] == ("key", "sec")
    assert call["json"]["source_addr"] == "ZAHANATI" and call["json"]["recipients"] == [{"recipient_id": 1, "dest_addr": "255712345678"}]
    assert "msimbo" in call["json"]["message"] and OtpCode.query.count() == 1


@pytest.mark.parametrize("answer", [
    FakeResponse(200, {"successful": False, "code": 111, "message": "Invalid Sender Id"}),
    FakeResponse(200, {"successful": True, "code": 100, "valid": 0, "invalid": 1}),
    FakeResponse(401, {"message": "Invalid credentials"}),
    FakeResponse(502, None),
])
def test_beem_rejection_is_reported_and_no_code_is_kept(client, beem, answer):
    beem.answers["/v1/send"] = [answer]
    r = client.post("/api/v1/auth/otp/request", json={"phone": "0712345678"})
    assert r.status_code == 503 and OtpCode.query.count() == 0      # the user can retry at once


def test_sms_test_command(app, client):
    out = app.test_cli_runner().invoke(args=["sms-test", "0712345678"])
    assert out.exit_code == 0 and "SMS accepted by memory" in out.output, out.output
    assert app.extensions["sms_outbox"][-1][0] == "+255712345678"
    assert app.test_cli_runner().invoke(args=["sms-test", "12345"]).exit_code != 0
