# Local PostgreSQL & Visual Database UI Guide

## Quick Start / Stop

```bash
# Start PostgreSQL + Adminer UI (persists portfolio_pgdata volume)
docker compose up -d

# Check container health & resource usage
docker compose ps
docker compose logs -f adminer

# Stop services cleanly without deleting database volume
docker compose stop

# Stop & remove containers/network (keeps portfolio_pgdata intact)
docker compose down
```

## Accessing the Visual UI (Adminer)

- **URL:** `http://127.0.0.1:8080` (bound to localhost only)
- **System:** `PostgreSQL`
- **Server:** `postgres` (pre-filled via `ADMINER_DEFAULT_SERVER`)
- **Username / Password / Database:** Values from `.env` (defaults in `.env.example`: `portfolio_user` / `portfolio_local_dev_password` / `portfolio`)

## Editing Projects, Translations, and Relations

- **Projects (`projects`):** Stores core metadata (`id`, `slug`, `location_id`, `start_date`/`start_raw`, `finish_date`/`finish_raw`, `is_ongoing`, `visible`, `profile_image`). Click any `id` or backward-key link (via `backward-keys` plugin) to jump to its translations, institutions, collaborators, tags, links, or images.
- **Translations (`project_translations`):** Keyed by `(project_id, lang)` across `en`, `es`, `zh`, `ja`. Edit `title`, `summary`, `category`, `problem`, `approach`, `outcome`, `quote`, `details`, `branch`, and `participation` directly.
- **Relations:**
  - `project_institutions` -> links `projects.id` to `institutions.id`
  - `project_collaborators` & `project_collaborator_roles` -> links collaborators and localized roles
  - `project_tags` -> links localized `tags`
  - `project_links` & `project_images` -> external links and relative image paths

## Known Data Caveats

- **Missing image on disk:** Project `66` references `images/UN1.jpg` (`profile_image_exists = false`, `file_exists = false`), which does not exist in `images/`.
- **Unverified fallback locations:** `12` locations referenced by `data/institutions.json` (e.g., `tokyo`, `Espoo, Finland`, `global`) were not in `data/locations.json` and are flagged `is_verified = false` in `locations`.
- **Fallback / inline institutions:** `8` unmatched string institutions (e.g., `NVIDIA`, `CISCO`, `tec-costar-rica`) and `2` inline dict institutions (`id=57`, `id=68`) are flagged `is_from_catalog = false` in `institutions`.
- **Sync reminder:** Direct UI edits change PostgreSQL only; `data/information.json` is not auto-updated, and re-running `scripts/migrate_information_json.py` will overwrite matching records from JSON.
