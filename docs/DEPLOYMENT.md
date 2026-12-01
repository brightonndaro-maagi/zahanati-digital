# Deployment guide

## 1. What you need
- A Linux server (2 GB RAM is enough to start), a domain name, Docker + Docker Compose **or** Python 3.12 + PostgreSQL 16.
- A [Beem Africa](https://beem.africa) account (SMS) and an [AzamPay](https://azampay.co.tz) account (payments).

## 2. Secrets (generate once, store safely)
```bash
python3 -c "import secrets;print(secrets.token_hex(32))"   # SECRET_KEY
python3 -c "import secrets;print(secrets.token_hex(32))"   # JWT_SECRET_KEY
python3 -c "import secrets;print(secrets.token_hex(24))"   # PAYMENT_CALLBACK_SECRET
flask generate-fernet-key                                   # FILE_ENCRYPTION_KEYS
```
> **Back up `FILE_ENCRYPTION_KEYS` separately from the database.** If the key is lost, prescription files and HEDHI data
> can never be read again. If it leaks, change it (see rotation below).

## 3. Docker Compose (recommended)
```bash
cp .env.example .env          # set FLASK_ENV=production, secrets, DB_PASSWORD, SMS_PROVIDER=beem + Beem keys, CORS_ORIGINS, DOMAIN
docker compose up -d --build
docker compose exec api flask create-admin
docker compose exec api flask seed-specialisations
curl http://127.0.0.1:5000/api/v1/health
docker compose --profile tls up -d        # HTTPS via Caddy (needs DNS pointing to the server, ports 80/443 open)
```
Services: `db` (PostgreSQL), `redis` (shared rate limits), `api` (gunicorn, runs `flask db upgrade` on start), `jobs`
(runs the scheduled commands every 5 minutes), `proxy` (Caddy, optional). Prescription files live in the `uploads` volume.

Migrations: the `migrations/` folder must exist in the image. Create it on your machine once
(`flask db init`, `flask db migrate`, `python scripts/install_migrations.py`) and commit it.

## 4. Without Docker
Follow the Quick start in the README, run with `gunicorn -w 3 -b 127.0.0.1:5000 run:app` behind nginx
(`deploy/nginx.conf`, TLS with certbot), and add cron lines:
```
*/5 * * * * cd /srv/zahanati && venv/bin/flask expire-orders && venv/bin/flask expire-payments
15 3 * * *  cd /srv/zahanati && venv/bin/flask purge-prescriptions && venv/bin/flask purge-inactive-hedhi
```
Set `PROXY_HOPS=1` so the app trusts the proxy's `X-Forwarded-For` (rate limits and audit IPs depend on it) and
`RATELIMIT_STORAGE_URI=redis://...` so limits are shared between workers.

## 5. Hosting with HTTPS (recommended setup)
**Where:** the app stores health data. Under the Personal Data Protection Act, 2022 a transfer of personal data out of
Tanzania needs a permit from the PDPC, so the simplest legal position is a server **in a Tanzanian data centre**. If you
choose a foreign cloud, get the lawyer's and PDPC's answer first (see [LEGAL_BRIEF.md](LEGAL_BRIEF.md)).

**Size to start:** 2 vCPU, 4 GB RAM, 40 GB SSD, Ubuntu 24.04 LTS or newer, a fixed public IP address.

```bash
# on the server, as a sudo user
sudo apt update && sudo apt -y upgrade
sudo apt -y install docker.io docker-compose-v2 ufw git
sudo ufw allow OpenSSH && sudo ufw allow 80/tcp && sudo ufw allow 443 && sudo ufw --force enable
sudo usermod -aG docker $USER && newgrp docker
git clone <your repository> /srv/zahanati && cd /srv/zahanati
cp .env.example .env && nano .env         # FLASK_ENV=production, secrets, DB_PASSWORD, DOMAIN, ACME_EMAIL, Beem, AzamPay
docker compose up -d --build
docker compose --profile tls up -d        # Caddy gets a Let's Encrypt certificate for DOMAIN automatically
docker compose exec api flask create-admin
docker compose exec api flask seed-specialisations
curl https://$DOMAIN/api/v1/health
```
1. Create a DNS **A record** `api.<your-domain>` -> the server IP *before* starting Caddy (it needs port 80 to prove the domain).
2. `deploy/Caddyfile` redirects HTTP to HTTPS, sends HSTS and security headers, limits request size and forwards to the API.
   The compose file sets `PROXY_HOPS=1` so the app sees the real client IP (rate limits, audit log).
3. Set `CORS_ORIGINS=https://<your web app domain>` and `SWAGGER_ENABLED=false` in production unless you want public docs.
4. Backups: `deploy/backup.sh` (database dump + encrypted files, keeps 14 days). Add to cron:
   `30 2 * * * cd /srv/zahanati && ./deploy/backup.sh`. Copy the backups to a second location and test a restore.
5. Updates: `git pull && docker compose up -d --build` (migrations run on start). After the first upgrade to this version run
   `docker compose exec api flask encrypt-health-data` once.

## 6. SMS: Beem Africa (spec 15.1 point 1)
1. Create an account at beem.africa, buy SMS credit, and request a **sender name** (e.g. `ZAHANATI`); approval takes time.
2. From the Beem dashboard copy the API key and secret key.
3. `.env`: `SMS_PROVIDER=beem`, `BEEM_API_KEY`, `BEEM_SECRET_KEY`, `BEEM_SOURCE_ADDR=<approved sender name>`.
4. Test: `docker compose exec api flask sms-test 07XXXXXXXX`. A rejection prints Beem's reason (wrong keys, sender not
   approved, no credit). The app refuses to start in production with missing Beem settings.

## 7. Payments: AzamPay (spec 15.1 point 2)
One aggregator account covers M-Pesa and Mixx by Yas (Tigo Pesa); Airtel Money is added later by adding `airtelmoney` to
`PAYMENT_NETWORKS` (the adapter already supports it).
1. **Sandbox:** register at https://developers.azampay.co.tz, create an app, copy *App name*, *Client ID*, *Client secret*
   (and *X-API-Key* if shown).
2. `.env`: `PAYMENT_PROVIDER=azampay`, `AZAMPAY_ENV=sandbox`, the credentials, and a random `AZAMPAY_CALLBACK_TOKEN`
   (`python3 -c "import secrets;print(secrets.token_urlsafe(32))"`).
3. In the AzamPay portal set the **callback URL** to
   `https://<DOMAIN>/api/v1/payments/azampay/callback/<AZAMPAY_CALLBACK_TOKEN>`. If AzamPay gives you a callback password,
   put it in `AZAMPAY_CALLBACK_PASSWORD`; if they publish their server addresses, put them in `AZAMPAY_CALLBACK_IPS`.
4. Check credentials: `docker compose exec api flask payment-check`. Then place an order in the app and pay with a sandbox
   number: the order becomes `paid` when the callback arrives. Payments with no callback fail after
   `PAYMENT_TIMEOUT_MINUTES` and their stock is released (`jobs` service).
5. **Live:** sign the merchant agreement with AzamPay (they will ask for KYC documents, usually company registration, TIN, business licence and a bank account), get
   production credentials, set `AZAMPAY_ENV=production`, update the callback URL in the merchant portal, and make one real
   small payment and one refund before opening to customers.
6. Before going live, ask AzamPay to confirm in writing: the callback body fields (the adapter reads `utilityref` = our
   payment id, `transactionstatus`, `amount`, `message`) and whether callbacks are signed; if they are, the signature check
   can be added in `verify_azampay_callback()` (`app/payments/services.py`).

The generic `POST /api/v1/payments/callback` (HMAC header `X-Signature`) stays available for the simulator and for any
other aggregator you may add later.

## 8. Operations
- **Health:** `GET /api/v1/health`. Every response has an `X-Request-ID`; error bodies contain it: ask users for it.
- **Logs:** gunicorn access log + application log on stdout (`docker compose logs -f api`).
- **Audit trail:** admin endpoint `/api/v1/admin/audit-logs`.
- **Backups:** `pg_dump` the database daily and snapshot the `uploads` volume; keep the encryption keys elsewhere.
- **Upgrades:** pull, rebuild, `flask db upgrade` (the compose `api` service does it automatically).
- **Key rotation:** put the new key *first*: `FILE_ENCRYPTION_KEYS=<new>,<old>`; all data stays readable and new data uses
  the new key. Remove the old key only after re-encrypting (or after the 2-year retention has passed).
- **Swagger in production:** set `SWAGGER_ENABLED=false` if you do not want to expose it.
