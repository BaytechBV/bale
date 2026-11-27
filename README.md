# bale.baytech.nl

Static multi-language (NL/EN/TR) site for children's ballet classes.

- Edit copy: `src/content.py` · studios: `src/studios.json` · styles/JS: `src/static/`
- Build: `cd src && python3 build.py` → `docs/` (served by GitHub Pages, CNAME bale.baytech.nl)
- Registrations (child only; studio form removed 11-27, no rental talk on the site per Utku): Firestore `bale-baytech` / collection `registrations` (create-only rules in `firebase/`)
- E-mail alerts: `.github/workflows/notify.yml` (every 10 min) runs `admin/notify.py` → Mailgun EU, sender kayit@mg.cosmohub.org → secret MAIL_TO.
  Secrets: GCP_SA_KEY (bale-notifier SA, datastore.user), MAILGUN_API_KEY (copied from cosmohub-baytech Secret Manager; no send rights on mail.baytech.nl).
