"""Payment provider adapters. An adapter implements `initiate(payment) -> provider_ref`; everything else (stock
reservation, protected callback, idempotency, timeouts, refunds) is provider-independent.

- simulator: development and tests only (you send the signed callback yourself).
- azampay:   AzamPay MNO checkout (M-Pesa, Mixx by Yas / Tigo Pesa, Airtel Money) through one aggregator account
             (spec 15.1 point 2). Credentials come from the AzamPay developer portal (sandbox) or merchant portal (live)."""
import time
import uuid
from datetime import datetime, timezone

from flask import current_app


class PaymentProviderError(Exception):
    pass


class SimulatorProvider:
    """Development/test provider: the 'customer' confirms by sending a signed callback yourself."""
    name = "simulator"

    def initiate(self, payment):
        return f"SIM-{uuid.uuid4().hex[:16]}"


class AzamPayProvider:
    """AzamPay collection API.
    1. POST {auth}/AppRegistration/GenerateToken {appName, clientId, clientSecret} -> data.accessToken (cached)
    2. POST {checkout}/azampay/mno/checkout {accountNumber, amount, currency, externalId, provider}
       -> the customer gets a USSD push and enters the PIN on the phone
    3. AzamPay POSTs the result to our callback URL (see app/payments/routes.py: azampay_callback).
    The externalId we send is the payment id; AzamPay returns it in the callback as `utilityref`."""
    name = "azampay"
    URLS = {
        "sandbox": ("https://authenticator-sandbox.azampay.co.tz", "https://sandbox.azampay.co.tz"),
        "production": ("https://authenticator.azampay.co.tz", "https://checkout.azampay.co.tz"),
    }
    NETWORKS = {"mpesa": "Mpesa", "tigopesa": "Tigo", "airtelmoney": "Airtel"}   # AzamPay still calls Mixx by Yas "Tigo"
    TIMEOUT = 20

    def __init__(self):
        cfg = current_app.config
        env = cfg.get("AZAMPAY_ENV", "sandbox")
        if env not in self.URLS:
            raise PaymentProviderError("AZAMPAY_ENV must be 'sandbox' or 'production'")
        auth, checkout = self.URLS[env]
        self.auth_url = (cfg.get("AZAMPAY_AUTH_URL") or auth).rstrip("/")
        self.checkout_url = (cfg.get("AZAMPAY_CHECKOUT_URL") or checkout).rstrip("/")
        self.app_name, self.client_id = cfg.get("AZAMPAY_APP_NAME"), cfg.get("AZAMPAY_CLIENT_ID")
        self.client_secret, self.api_key = cfg.get("AZAMPAY_CLIENT_SECRET"), cfg.get("AZAMPAY_API_KEY")
        if not (self.app_name and self.client_id and self.client_secret):
            raise PaymentProviderError("AzamPay credentials are not configured (AZAMPAY_APP_NAME, AZAMPAY_CLIENT_ID, AZAMPAY_CLIENT_SECRET)")

    # ---------------- token ----------------
    def _cache(self):
        return current_app.extensions.setdefault("azampay_token", {})

    def _token(self, force=False):
        import requests
        cache = self._cache()
        if not force and cache.get("token") and cache.get("expires", 0) > time.time() + 60:
            return cache["token"]
        try:
            r = requests.post(f"{self.auth_url}/AppRegistration/GenerateToken", timeout=self.TIMEOUT,
                              json={"appName": self.app_name, "clientId": self.client_id, "clientSecret": self.client_secret})
            body = r.json() if r.content else {}
        except (requests.RequestException, ValueError) as e:
            raise PaymentProviderError(f"AzamPay token request failed: {e}") from e
        token = (body.get("data") or {}).get("accessToken") if isinstance(body, dict) else None
        if r.status_code not in (200, 201) or not token:
            raise PaymentProviderError(f"AzamPay token refused (HTTP {r.status_code}): {body.get('message') if isinstance(body, dict) else ''}")
        cache["token"], cache["expires"] = token, self._expiry((body.get("data") or {}).get("expire"))
        return token

    @staticmethod
    def _expiry(value):
        try:
            dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.timestamp()
        except (TypeError, ValueError):
            return time.time() + 50 * 60   # unknown format: renew after 50 minutes

    # ---------------- checkout ----------------
    def initiate(self, payment):
        import requests
        provider = self.NETWORKS.get(payment.network)
        if not provider:
            raise PaymentProviderError(f"Network '{payment.network}' is not supported by AzamPay")
        external_id = str(payment.id)
        body = {"accountNumber": payment.payer_phone.lstrip("+"), "amount": str(payment.amount_tzs), "currency": "TZS",
                "externalId": external_id, "provider": provider,
                "additionalProperties": {"order_id": str(payment.order_id)}}
        for attempt in (1, 2):
            headers = {"Authorization": f"Bearer {self._token(force=attempt == 2)}", "Content-Type": "application/json"}
            if self.api_key:
                headers["X-API-Key"] = self.api_key
            try:
                r = requests.post(f"{self.checkout_url}/azampay/mno/checkout", json=body, headers=headers, timeout=self.TIMEOUT)
            except requests.RequestException as e:
                raise PaymentProviderError(f"AzamPay checkout request failed: {e}") from e
            if r.status_code == 401 and attempt == 1:
                continue   # token expired early: get a new one and retry once
            break
        try:
            data = r.json() if r.content else {}
        except ValueError:
            data = {}
        if r.status_code not in (200, 201) or not (isinstance(data, dict) and data.get("success")):
            msg = data.get("message") or data.get("title") if isinstance(data, dict) else None
            raise PaymentProviderError(f"AzamPay refused the checkout (HTTP {r.status_code}): {msg}")
        current_app.logger.info("AzamPay checkout accepted: payment=%s transactionId=%s", external_id, data.get("transactionId"))
        return external_id


_PROVIDERS = {"simulator": SimulatorProvider, "azampay": AzamPayProvider}


def get_provider():
    name = current_app.config["PAYMENT_PROVIDER"]
    if name not in _PROVIDERS:
        raise PaymentProviderError(f"Unknown payment provider '{name}'")
    return _PROVIDERS[name]()
