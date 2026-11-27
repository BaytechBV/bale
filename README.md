# bale.baytech.nl

Static multi-language (NL/EN/TR) site for children's ballet classes.

- Edit copy: `src/content.py` · studios: `src/studios.json` · styles/JS: `src/static/`
- Build: `cd src && python3 build.py` → `docs/` (served by GitHub Pages, CNAME bale.baytech.nl)
- Registrations: Firestore `bale-baytech` / collection `registrations` (create-only rules in `firebase/`)
