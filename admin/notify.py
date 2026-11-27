#!/usr/bin/env python3
"""E-mail every new registration (notified != true) via Mailgun, then mark it notified.
Env: GCP_SA_KEY (service-account JSON), MAILGUN_API_KEY, MAIL_TO. Runs in GitHub Actions every 10 min."""
import json, os, html, requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request

sa = service_account.Credentials.from_service_account_info(json.loads(os.environ["GCP_SA_KEY"]), scopes=["https://www.googleapis.com/auth/datastore"])
sa.refresh(Request())
H = {"Authorization": "Bearer " + sa.token}
DB = "https://firestore.googleapis.com/v1/projects/bale-baytech/databases/(default)/documents"
LABEL = {"parentName": "Veli / Parent", "email": "E-posta", "phone": "Telefon", "childName": "Çocuk", "childAge": "Yaş",
         "city": "Şehir", "level": "Seviye", "lessonLang": "Ders dili", "studio": "Tercih edilen yer", "days": "Günler",
         "message": "Not", "lang": "Site dili", "page": "Sayfa", "createdAt": "Zaman"}
DAYS = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]

q = {"structuredQuery": {"from": [{"collectionId": "registrations"}], "orderBy": [{"field": {"fieldPath": "createdAt"}, "direction": "DESCENDING"}], "limit": 50}}
docs = [r["document"] for r in requests.post(DB + ":runQuery", headers=H, json=q).json() if "document" in r]
new = [d for d in docs if not d["fields"].get("notified", {}).get("booleanValue")]
for d in new:
    f = {k: list(v.values())[0] for k, v in d["fields"].items()}
    if f.get("days"):
        f["days"] = ", ".join(DAYS[int(i)] for i in f["days"].split(",") if i.isdigit() and int(i) < 7)
    rows = "".join(f"<tr><td style='padding:4px 12px 4px 0;color:#6e5a61'>{LABEL[k]}</td><td><b>{html.escape(str(f[k]))}</b></td></tr>" for k in LABEL if f.get(k))
    subject = f"Yeni bale kaydı: {f.get('childName') or f.get('parentName')} ({f.get('childAge', '?')} yaş, {f.get('city', '?')})"
    r = requests.post("https://api.eu.mailgun.net/v3/mail.baytech.nl/messages", auth=("api", os.environ["MAILGUN_API_KEY"].strip()), data={
        "from": "Balletles Nederland <kayit@mail.baytech.nl>", "to": os.environ["MAIL_TO"].strip(), "subject": subject,
        "h:Reply-To": f.get("email", ""), "html": f"<h2 style='font-family:Georgia'>Yeni ön kayıt</h2><table>{rows}</table>"
        "<p style='color:#888;font-size:12px'>bale.baytech.nl · Yanıtla = veliye e-posta</p>"})
    r.raise_for_status()
    requests.patch(f"https://firestore.googleapis.com/v1/{d['name']}?updateMask.fieldPaths=notified", headers=H,
                   json={"fields": {"notified": {"booleanValue": True}}}).raise_for_status()
    print("mailed", d["name"].rsplit("/", 1)[1])
print(len(new), "new of", len(docs))
