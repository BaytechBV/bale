#!/usr/bin/env python3
"""List pre-registrations from Firestore (bale-baytech) as a table / CSV.
Uses the firebase CLI login of utkubayik@gmail.com.   python3 kayitlar.py [--csv out.csv] [--delete-test]"""
import json, os, sys, csv, urllib.request, urllib.parse

def token():
    d = json.load(open(os.path.expanduser("~/.config/configstore/firebase-tools.json")))
    rt = next(a for a in d["additionalAccounts"] + [d] if a["user"]["email"] == "utkubayik@gmail.com")["tokens"]["refresh_token"]
    b = urllib.parse.urlencode({"client_id": "563584335869-fgrhgmd47bqnekij5i8b5pr03ho849e6.apps.googleusercontent.com",
                                "client_secret": "j9iVZfS8kkCEFUPaAeJV0sAi", "refresh_token": rt, "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", b))["access_token"]

BASE = "https://firestore.googleapis.com/v1/projects/bale-baytech/databases/(default)/documents/registrations"
H = {"Authorization": "Bearer " + token()}
rows, page = [], ""
while True:
    d = json.load(urllib.request.urlopen(urllib.request.Request(f"{BASE}?pageSize=300&pageToken={page}", headers=H)))
    for doc in d.get("documents", []):
        r = {k: list(v.values())[0] for k, v in doc["fields"].items()}
        r["id"] = doc["name"].rsplit("/", 1)[1]
        rows.append(r)
    page = d.get("nextPageToken")
    if not page:
        break
rows.sort(key=lambda r: r.get("createdAt", ""))
if "--delete-test" in sys.argv:
    for r in [r for r in rows if r.get("parentName", "").startswith("TEST Claude")]:
        urllib.request.urlopen(urllib.request.Request(f"{BASE}/{r['id']}", headers=H, method="DELETE"))
        print("deleted", r["id"])
    sys.exit()
cols = ["createdAt", "type", "parentName", "email", "phone", "childName", "childAge", "city", "level", "lessonLang", "studio", "days", "lang", "message"]
if "--csv" in sys.argv:
    with open(sys.argv[sys.argv.index("--csv") + 1], "w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
for r in rows:
    print(" | ".join(str(r.get(c, ""))[:30] for c in cols[:12]))
print(len(rows), "registrations")
