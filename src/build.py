#!/usr/bin/env python3
"""Static site generator for bale.baytech.nl.  python3 build.py  ->  ../dist/
Data: content.py (copy), studios.json (map), credits.json (photo licences)."""
import json, re, shutil, html, unicodedata
from pathlib import Path
from content import *

BASE = "https://bale.baytech.nl"
EMAIL = "relations@baytech.nl"
FIREBASE = {"project": "bale-baytech", "key": "AIzaSyA0HGrHbwQan52lmv7Sn3tcXhDwVE8d5jI"}
SRC = Path(__file__).parent
OUT = SRC.parent / "docs"
LEAFLET = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/"
STUDIOS = json.load(open(SRC / "studios.json"))
CREDITS = json.load(open(SRC / "credits.json"))
e = html.escape


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def tr_loc(city):
    """Turkish locative suffix with vowel harmony + consonant assimilation: Utrecht'te, Amsterdam'da."""
    vowels = [c for c in city.lower() if c in "aeıioöuü"]
    back = not vowels or vowels[-1] in "aıou"
    d = "t" if city.lower()[-1] in "fstkçşhp" else "d"
    return f"{city}'{d}{'a' if back else 'e'}"


CITIES = {}
for s in STUDIOS:
    CITIES.setdefault(s["city"], []).append(s)
CITY_LIST = sorted(CITIES, key=lambda c: -len(CITIES[c]))


def url(lang, key, city=None):
    if city:
        return f"/{lang}/{CITY_BASE[lang]}/{slugify(city)}/"
    s = SLUGS[key][lang]
    return f"/{lang}/{s}/" if s else f"/{lang}/"


def fill(text, city, lang):
    if lang == "tr":
        text = text.replace("{city}'da", tr_loc(city))
    return text.replace("{city}", city)


def img(name, alt, cls="", eager=False):
    return (f'<img src="/img/{name}-1400.webp" srcset="/img/{name}-700.webp 700w, /img/{name}-1400.webp 1400w" '
            f'sizes="(max-width: 800px) 100vw, 50vw" alt="{e(alt)}" class="{cls}" '
            f'{"fetchpriority=high" if eager else "loading=lazy"} decoding="async">')


def head(lang, key, title, desc, path, alts, schema, city=None, extra=""):
    t = T[lang]
    links = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{u}">' for l, u in alts.items())
    links += f'<link rel="alternate" hreflang="x-default" href="{BASE}{alts["nl"]}">'
    og_img = f"{BASE}/img/hero-1400.webp"
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{path}">{links}
<meta property="og:type" content="website"><meta property="og:site_name" content="{BRAND}"><meta property="og:locale" content="{LOCALE[lang]}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#7a2e4a">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">{extra}
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head><body>"""


def header(lang, key, alts):
    t = T[lang]
    nav = "".join(f'<a href="{url(lang, k)}"{" aria-current=page" if k == key else ""}>{t["nav"][k]}</a>' for k in NAV)
    sw = "".join(f'<a href="{u}" hreflang="{l}" lang="{l}"{" aria-current=true" if l == lang else ""}>{l.upper()}</a>' for l, u in alts.items())
    return f"""<header class="top"><div class="wrap bar">
<a class="logo" href="{url(lang, 'home')}"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="/icons.svg#logo"/></svg><span>{BRAND}</span></a>
<input type="checkbox" id="menu" hidden><label for="menu" class="burger" aria-label="Menu"><span></span></label>
<nav>{nav}<a class="btn sm" href="{url(lang, 'register')}">{t["nav"]["register"]}</a></nav>
<div class="langs" aria-label="Language">{sw}</div></div></header><main>"""


def footer(lang):
    t = T[lang]
    cities = "".join(f'<a href="{url(lang, None, c)}">{e(c)}</a>' for c in sorted(CITY_LIST))
    pages = "".join(f'<a href="{url(lang, k)}">{t["nav"][k]}</a>' for k in ["home", "lessons", "teacher", "locations", "register", "faq", "privacy"])
    return f"""</main><footer><div class="wrap fgrid">
<div><p class="logo"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="/icons.svg#logo"/></svg><span>{BRAND}</span></p><p>{t["footer_about"]}</p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<div><h3>{BRAND}</h3><div class="flinks">{pages}</div></div>
<div><h3>{t["footer_cities"]}</h3><div class="flinks cols">{cities}</div></div></div>
<div class="wrap fine">© 2026 {BRAND} · <a href="{url(lang, 'privacy')}#credits">{t["credits"]}</a> · <a href="/nl/">NL</a> · <a href="/en/">EN</a> · <a href="/tr/">TR</a></div></footer>
<script src="/site.js" defer></script></body></html>"""


def org(lang):
    return {"@type": "DanceSchool", "@id": BASE + "/#school", "name": BRAND, "url": BASE + url(lang, "home"),
            "logo": BASE + "/favicon.svg", "image": BASE + "/img/hero-1400.webp", "email": EMAIL,
            "description": T[lang]["footer_about"], "areaServed": {"@type": "Country", "name": "Netherlands"},
            "knowsLanguage": ["nl", "en", "tr"], "address": {"@type": "PostalAddress", "addressCountry": "NL"},
            "sameAs": []}


def crumbs(lang, items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}


def courses(lang, city=None):
    t = T[lang]
    out = []
    for lv in LEVELS:
        name, d = t["levels"][lv["id"]]
        c = {"@type": "Course", "name": f"{name} ({lv['age']} {t['age']})" + (f" – {city}" if city else ""), "description": d,
             "provider": {"@id": BASE + "/#school"}, "inLanguage": ["nl", "en", "tr"],
             "educationalLevel": lv["id"], "audience": {"@type": "PeopleAudience", "suggestedMinAge": int(lv["age"].split("–")[0]), "suggestedMaxAge": int(lv["age"].split("–")[1])},
             "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "onsite", "courseWorkload": f"PT{lv['min']}M",
                                   "location": {"@type": "Place", "name": city or "Netherlands", "address": {"@type": "PostalAddress", "addressLocality": city or "", "addressCountry": "NL"}}},
             "offers": {"@type": "Offer", "category": "Paid", "availability": "https://schema.org/PreOrder", "url": BASE + url(lang, "register")}}
        out.append(c)
    return out


def level_cards(lang):
    t = T[lang]
    return '<div class="levels">' + "".join(f"""<article class="level"><div class="ph">{img(lv['img'], t['levels'][lv['id']][0])}</div>
<div class="lv-b"><p class="age">{lv['age']} {t['age']} · {lv['min']} {t['min']}</p><h3>{t['levels'][lv['id']][0]}</h3><p>{t['levels'][lv['id']][1]}</p></div></article>""" for lv in LEVELS) + "</div>"


def cta_band(lang, h, p, city=None):
    t = T[lang]
    q = f"?city={city}" if city else ""
    return f"""<section class="band"><div class="wrap center"><h2>{h}</h2><p>{p}</p><a class="btn lg light" href="{url(lang, 'register')}{q}">{t['cta']}</a><p class="badge">{t['langs_badge']}</p></div></section>"""


def map_block(studios, height="520px"):
    data = [{k: s.get(k) for k in ("name", "city", "address", "lat", "lng", "url", "note")} for s in studios if s.get("lat")]
    return f'<div class="map" style="height:{height}" data-studios="{e(json.dumps(data, ensure_ascii=False))}"></div>'


MAP_HEAD = (f'<link rel="stylesheet" href="{LEAFLET}leaflet.min.css" crossorigin="anonymous">'
            f'<script src="{LEAFLET}leaflet.min.js" crossorigin="anonymous" defer></script>')


# ---------------- pages ----------------
def page_home(lang):
    t, h = T[lang], T[lang]["home"]
    stats = "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in h["stats"])
    why = "".join(f'<div class="card"><svg aria-hidden="true"><use href="/icons.svg#i{i}"/></svg><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(h["why"]))
    steps = "".join(f'<li><span>{i+1}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(h["steps"]))
    cities = "".join(f'<a class="chip" href="{url(lang, None, c)}">{e(c)} <small>{len(CITIES[c])}</small></a>' for c in CITY_LIST[:16])
    body = f"""<section class="hero"><div class="wrap hgrid"><div class="htext">
<p class="badge">{t['langs_badge']}</p><h1>{h['h1']}</h1><p class="lead">{h['lead']}</p>
<div class="actions"><a class="btn lg" href="{url(lang, 'register')}">{t['cta']}</a><a class="btn lg ghost" href="{url(lang, 'lessons')}">{t['cta2']}</a></div></div>
<div class="himg">{img('hero', t['tagline'], 'r', True)}<div class="float">{img('kleuter', t['levels']['kleuter'][0], 'r')}</div></div></div>
<div class="wrap stats">{stats}</div></section>
<section><div class="wrap"><h2 class="center">{h['why_h']}</h2><div class="cards">{why}</div></div></section>
<section class="soft"><div class="wrap"><h2 class="center">{h['levels_h']}</h2>{level_cards(lang)}</div></section>
<section class="quote"><div class="wrap qgrid">{img('degas', 'Edgar Degas, The Rehearsal', 'r')}<blockquote>{h['quote']}</blockquote></div></section>
<section><div class="wrap"><h2 class="center">{h['steps_h']}</h2><ol class="steps">{steps}</ol></div></section>
<section class="soft"><div class="wrap"><h2 class="center">{h['map_h']}</h2><p class="center sub">{h['map_p']}</p>{map_block(STUDIOS, '460px')}<div class="chips">{cities}</div></div></section>
{cta_band(lang, h['cta_h'], h['cta_p'])}"""
    faq = T[lang]["faq"]["q"][:4]
    schema = {"@context": "https://schema.org", "@graph": [org(lang),
              {"@type": "WebSite", "@id": BASE + "/#web", "url": BASE + "/", "name": BRAND, "inLanguage": lang, "publisher": {"@id": BASE + "/#school"}},
              *courses(lang),
              {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    return h["title"], h["desc"], body, schema, MAP_HEAD


def page_lessons(lang):
    t, p = T[lang], T[lang]["lessons"]
    struct = "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in p["struct"])
    body = f"""<section class="phead"><div class="wrap"><h1>{p['h1']}</h1><p class="lead">{p['lead']}</p></div></section>
<section><div class="wrap">{level_cards(lang)}</div></section>
<section class="soft"><div class="wrap split">{img('lach', p['lang_h'], 'r')}<div><h2>{p['lang_h']}</h2><p>{p['lang_p']}</p><p class="flags"><span>🇳🇱 Nederlands</span><span>🇬🇧 English</span><span>🇹🇷 Türkçe</span></p></div></div></section>
<section><div class="wrap split rev"><div><h2>{p['struct_h']}</h2><ol class="struct">{struct}</ol></div>{img('barre', p['struct_h'], 'r')}</div></section>
<section class="soft"><div class="wrap split">{img('podium', p['season_h'], 'r')}<div><h2>{p['bring_h']}</h2><p>{p['bring']}</p><h2>{p['season_h']}</h2><p>{p['season']}</p></div></div></section>
{cta_band(lang, T[lang]['home']['cta_h'], T[lang]['home']['cta_p'])}"""
    schema = {"@context": "https://schema.org", "@graph": [org(lang), *courses(lang), crumbs(lang, [(t['nav']['home'], url(lang, 'home')), (p['h1'], url(lang, 'lessons'))])]}
    return p["title"], p["desc"], body, schema, ""


def page_teacher(lang):
    t, p = T[lang], T[lang]["teacher"]
    paras = "".join(f"<p>{x}</p>" for x in p["p"])
    vals = "".join(f'<div class="card"><h3>{a}</h3><p>{b}</p></div>' for a, b in p["values"])
    body = f"""<section class="phead"><div class="wrap split"><div><p class="badge">{t['langs_badge']}</p><h1>{p['h1']}</h1><p class="lead">{p['lead']}</p></div>{img('dancer', p['h1'], 'r tall', True)}</div></section>
<section><div class="wrap narrow">{paras}<p class="note">{p['note']}</p></div></section>
<section class="soft"><div class="wrap"><h2 class="center">{p['values_h']}</h2><div class="cards three">{vals}</div></div></section>
{cta_band(lang, T[lang]['home']['cta_h'], T[lang]['home']['cta_p'])}"""
    schema = {"@context": "https://schema.org", "@graph": [org(lang), crumbs(lang, [(t['nav']['home'], url(lang, 'home')), (t['nav']['teacher'], url(lang, 'teacher'))])]}
    return p["title"], p["desc"], body, schema, ""


def studio_list(lang, studios):
    p = T[lang]["locations"]
    return "".join(f"""<li><b>{e(s['name'])}</b><span>{e(s.get('address') or '')}{', ' + e(s['postcode']) if s.get('postcode') else ''} {e(s['city'])}</span>
{f'<small>{e(s["note"])}</small>' if s.get('note') else ''}{f'<a href="{e(s["url"])}" rel="nofollow noopener" target="_blank">{p["site"]} ↗</a>' if s.get('url') else ''}</li>""" for s in studios)


def page_locations(lang):
    t, p = T[lang], T[lang]["locations"]
    groups = "".join(f'<div class="cgroup"><h3><a href="{url(lang, None, c)}">{e(c)}</a></h3><ul class="slist">{studio_list(lang, CITIES[c])}</ul></div>' for c in sorted(CITY_LIST))
    body = f"""<section class="phead"><div class="wrap"><h1>{p['h1']}</h1><p class="lead">{p['lead']}</p></div></section>
<section><div class="wrap">{map_block(STUDIOS, '600px')}<p class="note">{p['disclaimer']}</p></div></section>
<section class="soft"><div class="wrap"><h2>{p['list_h']}</h2><div class="cgrid">{groups}</div></div></section>
<section><div class="wrap split">{img('studio', p['studio_h'], 'r')}<div><h2>{p['studio_h']}</h2><p>{p['studio_p']}</p><a class="btn" href="{url(lang, 'register')}#studio">{p['studio_btn']}</a></div></div></section>"""
    schema = {"@context": "https://schema.org", "@graph": [org(lang), crumbs(lang, [(t['nav']['home'], url(lang, 'home')), (p['h1'], url(lang, 'locations'))]),
              {"@type": "ItemList", "name": p["h1"], "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Place", "name": s["name"], "url": s.get("url"),
               "address": {"@type": "PostalAddress", "streetAddress": s.get("address"), "postalCode": s.get("postcode"), "addressLocality": s["city"], "addressCountry": "NL"},
               "geo": {"@type": "GeoCoordinates", "latitude": s["lat"], "longitude": s["lng"]}}} for i, s in enumerate(STUDIOS)]}]}
    return p["title"], p["desc"], body, schema, MAP_HEAD


def page_register(lang):
    t, p = T[lang], T[lang]["register"]
    f = p["f"]
    lv = "".join(f'<option value="{l["id"]}">{t["levels"][l["id"]][0]} ({l["age"]})</option>' for l in LEVELS)
    ll = "".join(f'<option value="{l}"{" selected" if l == lang else ""}>{LANG_NAME[l]}</option>' for l in LANGS)
    cities = "".join(f'<option value="{e(c)}">' for c in sorted(CITY_LIST))
    studios = "".join(f'<option value="{e(s["name"])} ({e(s["city"])})">' for s in sorted(STUDIOS, key=lambda s: s["city"]))
    days = "".join(f'<label class="day"><input type="checkbox" name="days" value="{i}"><span>{d}</span></label>' for i, d in enumerate(p["days"]))
    ages = "".join(f"<option>{a}</option>" for a in range(3, 18))
    common = f"""<input type="text" name="website" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<label class="chk"><input type="checkbox" name="consent" required> <span>{f['consent']} <a href="{url(lang, 'privacy')}">→</a></span></label>
<button class="btn lg" type="submit">{f['submit']}</button><p class="msg" role="status" aria-live="polite"></p>"""
    body = f"""<section class="phead"><div class="wrap split"><div><h1>{p['h1']}</h1><p class="lead">{p['lead']}</p><p class="badge">{t['langs_badge']}</p></div>{img('groep', p['h1'], 'r', True)}</div></section>
<section><div class="wrap narrow">
<div class="tabs" role="tablist"><a href="#child" role="tab" class="on">{p['tab_child']}</a><a href="#studio" role="tab">{p['tab_studio']}</a></div>
<form id="child" class="reg" data-type="child" data-ok="{e(p['ok'])}" data-err="{e(p['err'])}">
<div class="g2"><label>{f['parentName']}<input name="parentName" required autocomplete="name" maxlength="110"></label>
<label>{f['email']}<input name="email" type="email" required autocomplete="email" maxlength="190"></label>
<label>{f['phone']}<input name="phone" type="tel" autocomplete="tel" maxlength="30"></label>
<label>{f['childName']}<input name="childName" maxlength="60"></label>
<label>{f['childAge']}<select name="childAge" required><option value=""></option>{ages}</select></label>
<label>{f['city']}<input name="city" list="cities" required maxlength="60"><datalist id="cities">{cities}</datalist></label>
<label>{f['level']}<select name="level"><option value="">{p['any']}</option>{lv}</select></label>
<label>{f['lessonLang']}<select name="lessonLang">{ll}<option value="any">{p['any']}</option></select></label></div>
<label>{f['studio']}<input name="studio" list="studios" maxlength="140"><datalist id="studios">{studios}</datalist></label>
<fieldset><legend>{f['days']}</legend><div class="days">{days}</div></fieldset>
<label>{f['message']}<textarea name="message" rows="3" maxlength="1900"></textarea></label>{common}</form>
<form id="studio" class="reg" data-type="studio" hidden data-ok="{e(p['ok'])}" data-err="{e(p['err'])}">
<div class="g2"><label>{f['studioName']}<input name="studio" required maxlength="140"></label>
<label>{f['contactName']}<input name="parentName" required maxlength="110"></label>
<label>{f['email']}<input name="email" type="email" required maxlength="190"></label>
<label>{f['phone']}<input name="phone" type="tel" maxlength="30"></label>
<label>{f['city']}<input name="city" list="cities" required maxlength="60"></label></div>
<label>{f['studioMsg']}<textarea name="message" rows="4" maxlength="1900"></textarea></label>{common}</form>
</div></section>"""
    schema = {"@context": "https://schema.org", "@graph": [org(lang), crumbs(lang, [(t['nav']['home'], url(lang, 'home')), (p['h1'], url(lang, 'register'))])]}
    return p["title"], p["desc"], body, schema, f'<script>window.FB={json.dumps(FIREBASE)}</script>'


def page_faq(lang):
    t, p = T[lang], T[lang]["faq"]
    qs = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in p["q"])
    body = f"""<section class="phead"><div class="wrap"><h1>{p['h1']}</h1></div></section>
<section><div class="wrap split rev"><div class="faq">{qs}</div>{img('pointe', p['h1'], 'r')}</div></section>
{cta_band(lang, T[lang]['home']['cta_h'], T[lang]['home']['cta_p'])}"""
    schema = {"@context": "https://schema.org", "@graph": [org(lang), crumbs(lang, [(t['nav']['home'], url(lang, 'home')), (p['h1'], url(lang, 'faq'))]),
              {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["q"]]}]}
    return p["title"], p["desc"], body, schema, ""


def page_privacy(lang):
    t, p = T[lang], T[lang]["privacy"]
    paras = "".join(f"<p>{x}</p>" for x in p["p"])
    cred = "".join(f'<li>{e(c["title"])} – {e(c["author"])}, <a href="{e(c["url"])}" rel="nofollow noopener">{e(c["license"])}</a></li>' for c in CREDITS)
    body = f"""<section class="phead"><div class="wrap narrow"><h1>{p['h1']}</h1></div></section>
<section><div class="wrap narrow">{paras}<p><a href="mailto:{EMAIL}">{EMAIL}</a></p><h2 id="credits">{t['credits']}</h2><ul class="credits">{cred}</ul>
<p class="note">Wikimedia Commons. Map © OpenStreetMap contributors.</p></div></section>"""
    return p["title"], p["desc"], body, {"@context": "https://schema.org", "@graph": [org(lang)]}, ""


def page_city(lang, city):
    t, p = T[lang], T[lang]["city"]
    st = CITIES[city]
    lat, lng = sum(s["lat"] for s in st) / len(st), sum(s["lng"] for s in st) / len(st)
    near = sorted((c for c in CITY_LIST if c != city), key=lambda c: (CITIES[c][0]["lat"] - lat) ** 2 + (CITIES[c][0]["lng"] - lng) ** 2)[:6]
    nearl = "".join(f'<a class="chip" href="{url(lang, None, c)}">{e(c)}</a>' for c in near)
    why = "".join(f'<div class="card"><h3>{a}</h3><p>{b}</p></div>' for a, b in T[lang]["home"]["why"][:3])
    body = f"""<section class="phead"><div class="wrap split"><div><p class="badge">{t['langs_badge']}</p><h1>{fill(p['h1'], city, lang)}</h1><p class="lead">{fill(p['lead'], city, lang)}</p>
<a class="btn lg" href="{url(lang, 'register')}?city={e(city)}">{t['cta']}</a></div>{img('hero', fill(p['h1'], city, lang), 'r', True)}</div></section>
<section><div class="wrap"><h2>{fill(p['studios_h'], city, lang)}</h2><div class="split top">{map_block(st, '380px')}<ul class="slist">{studio_list(lang, st)}</ul></div>
<p class="note">{T[lang]['locations']['disclaimer']}</p></div></section>
<section class="soft"><div class="wrap"><div class="cards three">{why}</div></div></section>
<section><div class="wrap"><h2 class="center">{T[lang]['home']['levels_h']}</h2>{level_cards(lang)}</div></section>
<section class="soft"><div class="wrap center"><h2>{p['near_h']}</h2><div class="chips">{nearl}</div></div></section>
{cta_band(lang, T[lang]['home']['cta_h'], fill(p['cta_p'], city, lang), city)}"""
    schema = {"@context": "https://schema.org", "@graph": [org(lang), *courses(lang, city),
              crumbs(lang, [(t['nav']['home'], url(lang, 'home')), (t['nav']['locations'], url(lang, 'locations')), (city, url(lang, None, city))])]}
    return fill(p["title"], city, lang), fill(p["desc"], city, lang), body, schema, MAP_HEAD


PAGES = {"home": page_home, "lessons": page_lessons, "teacher": page_teacher, "locations": page_locations,
         "register": page_register, "faq": page_faq, "privacy": page_privacy}


def write(path, text):
    f = OUT / path.strip("/") / "index.html" if path.endswith("/") else OUT / path.strip("/")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "static", OUT)
    shutil.copytree(SRC / "img", OUT / "img")
    sitemap = []

    def emit(key, city=None):
        alts = {l: url(l, key, city) for l in LANGS}
        for lang in LANGS:
            title, desc, body, schema, extra = page_city(lang, city) if city else PAGES[key](lang)
            path = alts[lang]
            write(path, head(lang, key, title, desc, path, alts, schema, city, extra) + header(lang, key, alts) + body + footer(lang))
        if key != "privacy":
            sitemap.append(alts)

    for key in PAGES:
        emit(key)
    for c in CITY_LIST:
        emit("city", c)

    # root: language picker that redirects by browser language; canonical NL
    alts = {l: url(l, "home") for l in LANGS}
    root = head("nl", "home", T["nl"]["home"]["title"], T["nl"]["home"]["desc"], "/", alts, {"@context": "https://schema.org", "@graph": [org("nl")]},
                extra='<meta name="robots" content="noindex,follow"><script>var l=(navigator.language||"nl").slice(0,2);location.replace("/"+(["en","tr"].includes(l)?l:"nl")+"/")</script>')
    write("/index.html", root + '<main class="wrap center pick"><h1>' + BRAND + '</h1><p><a class="btn" href="/nl/">Nederlands</a> <a class="btn" href="/en/">English</a> <a class="btn" href="/tr/">Türkçe</a></p></main></body></html>')
    # 404
    write("/404.html", head("nl", "home", T["nl"]["notfound"], "", "/404.html", alts, {}, extra='<meta name="robots" content="noindex">') + header("nl", "home", alts)
          + f'<section class="phead"><div class="wrap center"><h1>404</h1><p>{T["nl"]["notfound"]} · Page not found · Sayfa bulunamadı</p><p><a class="btn" href="/nl/">Home</a></p></div></section>' + footer("nl"))
    # sitemap with hreflang
    urls = []
    for alts in sitemap:
        links = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE}{u}"/>' for l, u in alts.items())
        for u in alts.values():
            urls.append(f"<url><loc>{BASE}{u}</loc>{links}</url>")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
                                    + "".join(urls) + "</urlset>")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    (OUT / "CNAME").write_text(BASE.split("//")[1] + "\n")
    (OUT / "llms.txt").write_text(f"# {BRAND}\n> {T['en']['footer_about']}\n\n" + "\n".join(f"- [{T['en']['nav'][k]}]({BASE}{url('en', k)})" for k in PAGES) + "\n")
    print(len(urls), "sitemap urls,", len(CITY_LIST), "cities,", len(STUDIOS), "studios")


if __name__ == "__main__":
    build()
