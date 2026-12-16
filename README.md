# Zahanati Digital - Backend v3

Kulingana na `ZAHANATI_MVP_SPEC_EN.md`.

## 1. Kuanzisha
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # jaza funguo
export $(grep -v '^#' .env | grep -v '=$' | xargs)
python app.py                      # http://127.0.0.1:5000
```
Kwa majaribio ya ndani: `ZD_DEV=1` na `ZD_ENC_KEY` inaweza kuachwa tupu (itazalishwa kiotomatiki).
**Kwa uzalishaji:** `ZD_DEV` lazima iwe 0, na `ZD_ENC_KEY`, `ZD_ADMIN_KEY`, `ZD_PAY_SECRET`, `ZD_PEPPER` ziwekwe.

## 2. Majaribio
```bash
pytest -q
```
Majaribio 20 yanashughulikia: OTP, oda na umiliki, dawa za daktari, malipo, kuisha kwa oda, kughairi, kurejesha fedha,
madaktari, chat, maagizo ya daktari, huduma ya kwanza (kukaguliwa kabla ya kuonekana), elimu kwa mpangilio wa hatua,
HEDHI (imesimbwa na inaweza kufutwa), retention, na kumbukumbu za ukaguzi.

## 3. Kazi za matengenezo
- `python app.py purge`: inafuta agizo la daktari la zaidi ya miaka 2 na HEDHI ya wateja wasioingia kwa miaka 2.
  Iendeshwe kila siku kupitia cron au scheduler.

## 4. Mambo ya nje (yanahitaji funguo na uthibitisho)
| Eneo | Hali | Cha kufanya |
|---|---|---|
| SMS (Beem) | `send_sms()` inaita `apisms.beem.africa/v1/send` | Thibitisha endpoint, payload na jina la mtumaji dhidi ya nyaraka |
| Malipo (aggregator) | `initiate_payment()` na `refund_payment()` zinaita `ZD_PAY_BASE` | Badilisha njia (`/payments`, `/refunds`) na payload kulingana na aggregator aliyechaguliwa |
| Uthibitisho wa madaktari | Admin kwa mkono | Automatic check ya baraza inasubiri ruhusa rasmi |

Bila funguo, na bila `ZD_DEV=1`, endpoints hizi zinarudisha 503 badala ya kudanganya.

## 5. Usalama wa data
- Agizo la daktari, ujumbe wa chat, na HEDHI vimesimbwa kwa Fernet (AES). Funguo iko kwenye `ZD_ENC_KEY`, si kwenye msimbo.
- Faili za agizo na leseni zimesimbwa kwenye diski.
- Kila upatikanaji wa data nyeti unaandikwa kwenye `audit_log`.
- Maudhui ya huduma ya kwanza na elimu yanaonekana tu baada ya `publish` yenye jina la mkaguzi.

## 6. Hifadhidata
Muundo mpya umeongezwa (madaktari, chat, maudhui, HEDHI). Kama una `zahanati.db` ya zamani, **ifute** kabla ya kuanza.
Kwa uzalishaji, PostgreSQL inapendekezwa; SQLite inatosha kwa majaribio.

## 7. Njia kuu za API
| Njia | Kazi | Nani |
|---|---|---|
| POST /api/auth/otp/request, /verify | OTP ya wateja | Mteja |
| GET /api/medicines/search?q= | Tafuta dawa | Yeyote |
| POST /api/orders | Agiza | Mteja |
| POST /api/orders/<id>/prescription | Pakia agizo | Mteja |
| POST /api/orders/<id>/pay | Anza malipo | Mteja |
| POST /api/orders/<id>/cancel | Ghairi (kabla ya malipo) | Mteja |
| GET /api/orders/mine | Oda zangu | Mteja |
| POST /api/consultations | Anza chat na daktari | Mteja |
| GET/POST /api/consultations/<id>/messages | Soma/tuma ujumbe | Mteja |
| POST /api/pharmacies/register, /login | Famasia | Famasia |
| GET/POST/PATCH /api/pharmacy/medicines | Stock na bei | Famasia |
| GET /api/pharmacy/orders | Oda zangu | Famasia |
| GET /api/pharmacy/orders/<id>/prescription | Soma agizo | Famasia |
| PATCH /api/pharmacy/orders/<id>/prescription | Idhinisha/kataa | Famasia |
| PATCH /api/pharmacy/orders/<id> | Ready/collected/cancelled | Famasia |
| POST /api/pharmacy/orders/<id>/refund | Rejesha fedha | Famasia |
| POST /api/pharmacy/licence-doc | Pakia leseni | Famasia |
| POST /api/doctors/register, /login | Daktari | Daktari |
| GET/PATCH /api/doctor/dashboard, /profile | Dashibodi | Daktari |
| GET /api/doctor/inbox | Kikasha | Daktari |
| GET/POST /api/doctor/consultations/<id>/messages | Chat | Daktari |
| POST /api/doctor/consultations/<id>/prescriptions | Andika agizo | Daktari |
| POST /api/doctor/licence-doc | Pakia leseni | Daktari |
| GET /api/doctors/public, /api/doctors/<id>/badge | Orodha na badge | Umma |
| GET /api/first-aid?q=, /api/first-aid/<slug> | Huduma ya kwanza | Umma |
| GET /api/education, /api/education/<slug> | Elimu ya uzazi | Umma |
| GET/PUT/DELETE /api/hedhi | HEDHI | Mteja |
| GET/POST /api/admin/pharmacies..., /api/admin/doctors... | Idhini | Admin |
| PATCH /api/admin/doctors/<id>/licence | Hali ya leseni | Admin |
| GET /api/admin/licence-docs, /<id>/file | Kuona leseni | Admin |
| POST /api/admin/content/<kind> | Rasimu ya maudhui | Admin |
| POST /api/admin/content/<kind>/<slug>/publish | Chapisha (na mkaguzi) | Admin |
| GET /api/admin/audit | Kumbukumbu | Admin |

Ufunguo wa admin unatumwa kwenye kichwa `X-Admin-Key`.
