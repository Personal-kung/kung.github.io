SUMMARIZEOF
# Kelvin Kung — Portfolio Project Summary

> Personal engineering portfolio website for **Kelvin Kung** (Electrical & Electronics Engineer, VLSI researcher at Kyushu Institute of Technology), hosted at [kung.github.io](https://kung.github.io/).

## 1. Purpose & Tech Stack

The site showcases Kelvin's academic, research, and professional work across Panama, Japan, and international collaborations (UTP, Kyushu Institute of Technology, IEEE, RoboCup Jr., etc.). It is a public portfolio aimed at engineers, researchers, academic institutions, and professional collaborators.

**Stack (static, no build step on `main`):**
- **HTML5 / CSS3** — semantic markup (`index.html`), external `style.css`, responsive Flex/Grid layout, language selector, animated hero mosaic, globe visualization.
- **Vanilla JavaScript** — single IIFE module (`script.js` ~45 KB) handling: tile-grid mosaic, globe.gl 3D points, category/year filters, grid/timeline/accordion/interactive views, stats counters, lazy loading (IntersectionObserver), and multilingual i18n (EN / 中文 / 日本語 / ES).
- **Firebase** — config in `config.js`; testing setup in `firebase_testing/`.
- **JSON data-driven** — four JSON files in `data/` fetched at runtime; no server-side rendering.
- **Images** — ~300 files in `images/` (photos, diagrams, logos, thumbnails in `images/thumbnails/`).
- **No npm/Node build** on `main`; `script.js` is loaded as-is. A separate branch adds PostgreSQL + Docker (see §4).

## 2. Directory Structure

```
kung.github.io/
├── index.html                 # entry point
├── style.css                  # main stylesheet
├── script.js                  # PortfolioApp IIFE (~45 KB)
├── config.js                  # Firebase config
├── details.html               # single-project detail page
├── details.js                 # detail-page logic (?projectId=...)
├── details.css                # detail-page styles
├── portfolio_summary.html     # alternate static portfolio summary view
├── portfolio_summary.js       # data fetch + render for the summary page
├── aux.py                     # utility: extracts institution IDs from information.json → institutions_extracted.json
├── institutions_extracted.json# derived from information.json (institution field)
├── favicon.svg
├── .env                       # PostgreSQL credentials (see warning below)
│
├── data/                      # ← data layer (see detailed note below)
│   ├── information.json       # 75 project entries (808 KB)
│   ├── collaborators.json     # 33 collaborators
│   ├── institutions.json      # 24 institutions
│   ├── locations.json         # project locations (id, city, country, lat, lng)
│   ├── template.json          # entry schema template
│   ├── aux.md                 # master prompt/instructions for creating entries
│   ├── 3d_models/             # (empty)
│   └── documents/             # travel_link.pdf
│
├── images/                    # ~300 assets + thumbnails/
├── firebase_testing/          # firebase.json, public/{index,404}.html
├── db/init/                   # empty on main; schema lives on feat/postgres-docker-migration
└── .venv/                     # python venv (untracked)
```

**Tracked on `main`:** 541 files (506 in `images/` alone). `.gitignore` is **absent on `main`** — see §4.

### Data layer detail (`data/`)

- **`information.json`** — array of 75 project objects: `id`, multilingual `title`/`summary`/`category` (en/es/zh/ja), `tags` (per language), `start`/`finish`, `location`, `content` (problem/approach/outcome/quote), `links` (e.g. UTP, UTP2 → {url, type}), `collaborators` (IDs referencing collaborators.json), `institution` (single institution ID string), `branch`, `participation`, `profile_image`, `images[]`, `visible` flag. Categories include Academic, Research, Professional, Leadership & International, Academic & Industry.
- **`collaborators.json`** — 33 people: `id`, `image_url`, `webpage`, `email`, multilingual `name`/`title`/`university`/`branch`/`country`.
- **`institutions.json`** — 24 orgs: `id`, multilingual `name`/`shortName`/`type`/`description`, `logo`, `website`, `location`, `color`.
- **`locations.json`** — `{id, city, country, lat, lng, is_verified}` per location.
- **`template.json`** — canonical entry schema.

## 3. Key Components & Entry Points

| Component | File | Role |
|---|---|---|
| **Home page** | `index.html` + `script.js` + `style.css` | Hero tile-grid mosaic (from project images), About, animated stats counters, Highlights (tag-based), Product Portfolios, **Global Experience** (globe.gl 3D point map), Institutions grid, Collaborators cards, Experience summary (accordion), Projects (grid/timeline/accordion/interactive views, category filter, year filter), Contact, multilingual footer. |
| **`PortfolioApp.init()`** | `script.js:908` | On DOMContentLoaded: detects language, then `Promise.all(fetch(data/information.json), fetch(data/collaborators.json), fetch(data/institutions.json), fetch(data/locations.json))` → filters `visible` entries → `refreshAllViews()`, `renderHero()`, `switchViewMode('timeline')`, `setupStats()`. |
| **Project detail page** | `details.html` + `details.js` | Reads `?projectId=` from URL (`URLSearchParams`), fetches `information.json` + `institutions.json` + `collaborators.json`, finds project by id, renders detail view. |
| **Portfolio summary page** | `portfolio_summary.html` + `portfolio_summary.js` | Alternate grouped/summary rendering of projects. |
| **Utils** | `aux.py` | Generates institution IDs from names in `information.json`, writes `institutions_extracted.json`. |
| **Firebase config** | `config.js` | `window.FIREBASE_CONFIG` (apiKey, authDomain, projectId, storageBucket, messagingSenderId, appId, measurementId). |

**Global experience globe:** uses `globe.gl` CDN (`https://unpkg.com/globe.gl`); `renderGlobalExperience()` plots points from `locations.json` joined with project counts, with hover info panel.

## 4. How to Run / Build

**Static site (current `main`):**
```bash
# from repo root, serve with any static server
python3 -m http.server 8000
# or: npx serve .
```
Then open `http://localhost:8000`. No install/build. **Note:** must be served over HTTP — opening via `file://` will fail `fetch('data/*.json')` (CORS). VS Code Live Server is configured on port 5501 (`.vscode/settings.json`).

**Branches:**
- **`main`** — current JSON-driven static site.
- **`db_implementation`** — placeholder for the database migration; currently behind `main` by 4 commits (it is an ancestor of `main` at `ec5516e`). **All `data/`-layer work for the DB migration should happen here**, not on `main`.
- **`feat/postgres-docker-migration`** — has a working PostgreSQL path: `docker-compose.yml` (postgres:17-alpine + Adminer), schema `db/init/01_schema.sql` (15 tables: languages, locations, institutions, institution_translations, collaborators, collaborator_translations, projects, project_translations, project_institutions, project_collaborators(_roles), tags, project_tags, project_links, project_images), migration script `scripts/migrate_information_json.py` (~937 lines, idempotent upserts, dry-run via args), verifier `scripts/verify_migration.py`, `.env.example`, `.gitignore`, `requirements.txt`. Run: `docker compose up -d` → Adminer at `http://127.0.0.1:8080`, then `python3 scripts/migrate_information_json.py`.
- **`Engineering-OS`** — unrelated authentication/hardware-handshake experiment.

**⚠️ Known issue to fix:** `.env` (with `POSTGRES_PASSWORD` and `DATABASE_URL`) is **tracked in git** and no `.gitignore` exists on `main`. The DB-migration branch adds both. Rotate the password and untrack `.env` before pushing anywhere public.

**Working-tree note:** `data/information.json` currently has an uncommitted change (adds a `UTP2` link). Per the branch policy above, data-layer edits belong on `db_implementation`; this summary commit intentionally stages only `SUMMARY.md`.
