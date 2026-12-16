#!/usr/bin/env python3
"""
Migrate all JSON files from data/ into a normalized SQLite relational database.

Tables created:
  locations            — location cities (id PK, lat/lng)
  institutions         — institution metadata (id PK, logo, website, location FK, active)
  institution_translations  — multilingual name/description fields
  collaborators        — collaborator contact info (name, email)
  collaborator_translations  — multilingual name/title/university/branch/country
  information          — main project/event records (id PK, dates, FKs)
  information_translations  — multilingual title/summary/category/participation/quote
  information_tags      — many-to-many tags per info item + language
  information_links     — key/value links per info item
  information_collaborators  — many-to-many with extra role text
  information_institutions  — many-to-many institutions per info item
"""

import json
import sqlite3
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) or "."
DATA_DIR = os.path.join(BASE, "data")
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE, "db", "kung.db"))
LANGUAGES = ["en", "es", "ja", "zh"]


def ml(value_dict, lang):
    """Extract text for a language from a dict like {'en': ..., 'es': ..., ...}."""
    if not isinstance(value_dict, dict):
        return ""
    return value_dict.get(lang, "")


def sg(d, key, default=""):
    """Safe dict get: return d[key] if d is a dict, else default."""
    return d.get(key, default) if isinstance(d, dict) else default


WIN_ONLY = False
if "win32" in str(os.name).lower():
    WIN_ONLY = True


def make_id(name):
    """Create a simple ID slug from a name string."""
    return (
        name.lower()
            .replace("&", "and")
            .replace("/", "-")
            .replace(",", "")
            .replace(".", "")
            .replace("(", "")
            .replace(")", "")
            .replace("'", "")
            .replace("  ", " ")
            .strip()
            .replace(" ", "-")
    )


# ---------------------------------------------------------------------------
# Setup SQLite
# ---------------------------------------------------------------------------
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA journal_mode=WAL")
conn.execute("PRAGMA foreign_keys=ON")
cur = conn.cursor()

# ---------------------------------------------------------------------------
# Create tables
# ---------------------------------------------------------------------------
cur.executescript("""
-- locations: from data/locations.json
CREATE TABLE locations (
    id TEXT PRIMARY KEY,
    city TEXT NOT NULL,
    country TEXT NOT NULL,
    lat REAL,
    lng REAL
);

-- institutions: from data/institutions.json
CREATE TABLE institutions (
    id TEXT PRIMARY KEY,
    logo TEXT,
    website TEXT,
    location_id TEXT REFERENCES locations(id),
    active INTEGER NOT NULL DEFAULT 1
);

-- institution_translations: multilingual fields
CREATE TABLE institution_translations (
    institution_id TEXT REFERENCES institutions(id),
    language TEXT NOT NULL,
    name TEXT,
    short_name TEXT,
    type TEXT,
    description TEXT,
    summary TEXT,
    analogy TEXT,
    PRIMARY KEY (institution_id, language)
);

-- collaborators: from data/collaborators.json plus extracted from info
CREATE TABLE collaborators (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    image_url TEXT,
    webpage TEXT
);

-- collaborator_translations: multilingual name/roles
CREATE TABLE collaborator_translations (
    collaborator_id INTEGER REFERENCES collaborators(id),
    language TEXT NOT NULL,
    name TEXT,
    title TEXT,
    university TEXT,
    branch TEXT,
    country TEXT,
    PRIMARY KEY (collaborator_id, language)
);

-- information: from data/information.json
CREATE TABLE information (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    json_id INTEGER NOT NULL,
    start_date TEXT,
    finish_date TEXT,
    location_id TEXT REFERENCES locations(id),
    profile_image TEXT,
    visible INTEGER NOT NULL DEFAULT 1,
    financing TEXT,
    product TEXT,
    highlight INTEGER NOT NULL DEFAULT 0,
    details_json TEXT
);

-- information_translations: multilingual title/summary/category/participation/quote
CREATE TABLE information_translations (
    information_id INTEGER REFERENCES information(id),
    language TEXT NOT NULL,
    title TEXT,
    summary TEXT,
    category TEXT,
    participation TEXT,
    quote TEXT,
    PRIMARY KEY (information_id, language)
);

-- information_tags: many-to-many tags per info item + language
CREATE TABLE information_tags (
    information_id INTEGER REFERENCES information(id),
    language TEXT NOT NULL,
    tag TEXT NOT NULL,
    PRIMARY KEY (information_id, language, tag)
);

-- information_links: key/value links per info item
CREATE TABLE information_links (
    information_id INTEGER REFERENCES information(id),
    link_key TEXT,
    link_value TEXT,
    link_type TEXT,
    PRIMARY KEY (information_id, link_key)
);

-- information_collaborators: many-to-many info-collab links
CREATE TABLE information_collaborators (
    information_id INTEGER REFERENCES information(id),
    collaborator_id INTEGER REFERENCES collaborators(id),
    role TEXT,
    PRIMARY KEY (information_id, collaborator_id)
);

-- information_institutions: many-to-many info-institution links
CREATE TABLE information_institutions (
    information_id INTEGER REFERENCES information(id),
    institution_id TEXT REFERENCES institutions(id),
    PRIMARY KEY (information_id, institution_id)
);
""")

# ---------------------------------------------------------------------------
# Load & migrate locations.json
# ---------------------------------------------------------------------------
print("Loading locations...")
with open(os.path.join(DATA_DIR, "locations.json")) as f:
    locations = json.load(f)

loc_id_set = set()
for item in locations:
    db_id = item["id"]
    loc_id_set.add(str(db_id))
    cur.execute(
        "INSERT INTO locations (id, city, country, lat, lng) VALUES (?, ?, ?, ?, ?)",
        (db_id, item["city"], item["country"], item.get("lat"), item.get("lng")),
    )
print(f"  Inserted {len(locations)} locations ({len(loc_id_set)} unique)")

# ---------------------------------------------------------------------------
# Load & migrate institutions.json
# ---------------------------------------------------------------------------
print("Loading institutions...")
with open(os.path.join(DATA_DIR, "institutions.json")) as f:
    inst_data = json.load(f)

inst_id_map = {}
for item in inst_data:
    db_id = str(item["id"])
    inst_id_map[db_id] = db_id  # use the TEXT PK directly
    logo = item.get("logo")
    website = item.get("website")
    # institution.location is free-text like "Tokyo, Japan" — NOT a locations.id.
    # Store as NULL FK and keep free-text if needed in a future column. For now,
    # we do not try to map it to locations; we look up by known IDs only.
    loc_id = item.get("location")
    if loc_id not in loc_id_set:
        loc_id = None
    active = 1 if item.get("active") else 0

    cur.execute(
        "INSERT INTO institutions (id, logo, website, location_id, active) VALUES (?, ?, ?, ?, ?)",
        (db_id, logo, website, loc_id, active),
    )

    for lang in LANGUAGES:
        cur.execute(
            """INSERT INTO institution_translations
               (institution_id, language, name, short_name, type, description, summary, analogy)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (db_id, lang,
             ml(item.get("name"), lang),
             ml(item.get("shortName"), lang) if isinstance(item.get("shortName"), dict) else "",
             ml(item.get("type"), lang),
             ml(item.get("description"), lang),
             ml(item.get("summary"), lang),
             ml(item.get("analogy"), lang)),
        )
print(f"  Inserted {len(inst_data)} institutions with translations")

# ---------------------------------------------------------------------------
# Load & migrate collaborators.json
# ---------------------------------------------------------------------------
print("Loading collaborators...")
with open(os.path.join(DATA_DIR, "collaborators.json")) as f:
    collab_data = json.load(f)

collab_id_map = {}  # english name -> configurator id (integer rowid)
for item in collab_data:
    cur.execute(
        "INSERT INTO collaborators (email, image_url, webpage) VALUES (?, ?, ?)",
        ("", sg(item, "image_url"), sg(item, "webpage")),
    )
    cb_id = cur.lastrowid

    for lang in LANGUAGES:
        cur.execute(
            """INSERT INTO collaborator_translations
               (collaborator_id, language, name, title, university, branch, country)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (cb_id, lang,
             ml(item.get("name"), lang),
             ml(item.get("title"), lang),
             ml(item.get("university"), lang),
             ml(item.get("branch"), lang),
             ml(item.get("country"), lang)),
        )

    en_name = ml(sg(item, "name"), "en")
    if en_name:
        collab_id_map[en_name] = cb_id

print(f"  Inserted {len(collab_data)} collaborators with translations")

# ---------------------------------------------------------------------------
# Load & migrate information.json
# ---------------------------------------------------------------------------
print("Loading information.json (73 records)...")
with open(os.path.join(DATA_DIR, "information.json")) as f:
    info_data = json.load(f)

# Auto-create missing location stubs for free-text values referenced by info
for item in info_data:
    loc_str = sg(item, "location")
    if loc_str and loc_str not in loc_id_set:
        # Create a stub location so the FK is satisfied
        cur.execute(
            "INSERT INTO locations (id, city, country, lat, lng) VALUES (?, ?, ?, ?, ?)",
            (loc_str, loc_str, "", None, None),
        )
        loc_id_set.add(str(loc_str))
        print(f"  Created stub location for '{loc_str}'")

for item in info_data:
    info_id = item["id"]
    start = sg(item, "start")
    finish = sg(item, "finish")
    loc_id_str = sg(item, "location") if sg(item, "location") in loc_id_set else None
    profile_image = sg(item, "profile_image")
    visible = 1 if sg(item, "visible") else 0
    financing = sg(item, "financing")
    product = sg(item, "Product")
    highlight = sg(item, "highlight")
    details_json = json.dumps(item.get("details"), ensure_ascii=False) if isinstance(item.get("details"), dict) else None

    cur.execute(
        """INSERT INTO information
           (json_id, start_date, finish_date, location_id, profile_image, visible, financing, product, highlight, details_json)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (info_id, start, finish, loc_id_str, profile_image, visible, financing, product, highlight, details_json),
    )
    inf_rowid = cur.lastrowid

    # Translations: title, summary, category, participation, quote
    for lang in LANGUAGES:
        cur.execute(
            """INSERT INTO information_translations
               (information_id, language, title, summary, category, participation, quote)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (inf_rowid, lang,
             ml(item.get("title"), lang),
             ml(item.get("summary"), lang),
             ml(item.get("category"), lang),
             ml(item.get("participation"), lang),
             ml(item.get("quote"), lang)),
        )

    # Tags: multilingual dict of arrays
    tags_dict = sg(item, "tags")
    if isinstance(tags_dict, dict):
        for lang in LANGUAGES:
            tag_list = tags_dict.get(lang, [])
            if isinstance(tag_list, list):
                for tag in tag_list:
                    clean_tag = tag.replace("<strong>", "").replace("</strong>", "").strip()
                    if clean_tag:
                        cur.execute(
                            """INSERT INTO information_tags
                               (information_id, language, tag)
                               VALUES (?, ?, ?)""",
                            (inf_rowid, lang, clean_tag),
                        )

    # Links: dict of key -> {url, type}
    links_dict = sg(item, "links")
    if isinstance(links_dict, dict):
        for key, val in links_dict.items():
            url = val.get("url", "") if isinstance(val, dict) else ""
            ltype = val.get("type", "") if isinstance(val, dict) else ""
            cur.execute(
                """INSERT INTO information_links
                   (information_id, link_key, link_value, link_type)
                   VALUES (?, ?, ?, ?)""",
                (inf_rowid, key, url, ltype),
            )

    # Collaborators: array of objects with name, email, roles
    collabs_arr = sg(item, "collaborators")
    if isinstance(collabs_arr, list):
        for collab_entry in collabs_arr:
            if isinstance(collab_entry, dict):
                collab_name_obj = collab_entry.get("name", {})
                if not isinstance(collab_name_obj, dict):
                    continue
                en_name = ml(collab_name_obj, "en")
                role_en = ml(sg(collab_entry, "roles"), "en") if isinstance(sg(collab_entry, "roles"), dict) else ""
                email_val = sg(collab_entry, "email")

                if en_name and en_name in collab_id_map:
                    cb_id = collab_id_map[en_name]
                else:
                    # Create new collaborator
                    cur.execute(
                        "INSERT INTO collaborators (email, image_url, webpage) VALUES (?, ?, ?)",
                        (email_val, sg(collab_entry, "image_url"), sg(collab_entry, "webpage")),
                    )
                    cb_id = cur.lastrowid
                    for lang in LANGUAGES:
                        cur.execute(
                            """INSERT INTO collaborator_translations
                               (collaborator_id, language, name, title, university, branch, country)
                               VALUES (?, ?, ?, ?, ?, ?, ?)""",
                            (cb_id, lang,
                             ml(collab_name_obj, lang),
                             ml(sg(collab_entry, "title"), lang) if isinstance(sg(collab_entry, "title"), dict) else "",
                             ml(sg(collab_entry, "university"), lang) if isinstance(sg(collab_entry, "university"), dict) else "",
                             ml(sg(collab_entry, "branch"), lang) if isinstance(sg(collab_entry, "branch"), dict) else "",
                             ml(sg(collab_entry, "country"), lang) if isinstance(sg(collab_entry, "country"), dict) else ""),
                        )
                    if en_name:
                        collab_id_map[en_name] = cb_id

                cur.execute(
                    """INSERT INTO information_collaborators
                       (information_id, collaborator_id, role)
                       VALUES (?, ?, ?)""",
                    (inf_rowid, cb_id, role_en),
                )

    # Institution (polymorphic: dict, list, or string)
    inst_field = sg(item, "institution")
    if isinstance(inst_field, dict):
        en_list = sg(inst_field, "en", "").split("<br>")
        lang_lists = {lang: sg(inst_field, lang, "").split("<br>") for lang in LANGUAGES}
        seen = set()
        for i, en_name in enumerate(en_list):
            en_name = en_name.strip()
            if not en_name:
                continue
            inst_id = make_id(en_name)
            if inst_id in seen:
                continue
            seen.add(inst_id)

            if inst_id not in inst_id_map:
                cur.execute(
                    "INSERT INTO institutions (id, logo, website, location_id, active) VALUES (?, ?, ?, ?, ?)",
                    (inst_id, "", None, None, 1),
                )
                inst_id_map[inst_id] = inst_id

            # Always insert translations if we just inserted the institution,
            # or if the name maps to an existing institution with no translations yet.
            # Use INSERT OR IGNORE semantics by checking existence.
            for lang in LANGUAGES:
                lang_list = lang_lists.get(lang, [])
                name_val = lang_list[i] if i < len(lang_list) else ""
                cur.execute(
                    """INSERT OR IGNORE INTO institution_translations
                       (institution_id, language, name, short_name, type, description, summary, analogy)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (inst_id, lang, name_val, name_val, "", "", "", ""),
                )

            cur.execute(
                """INSERT OR IGNORE INTO information_institutions
                   (information_id, institution_id)
                   VALUES (?, ?)""",
                (inf_rowid, inst_id),
            )

    elif isinstance(inst_field, list):
        for inst_name in inst_field:
            if not isinstance(inst_name, str):
                continue
            inst_name = inst_name.strip()
            if not inst_name:
                continue
            inst_id = make_id(inst_name)
            if inst_id not in inst_id_map:
                cur.execute(
                    "INSERT INTO institutions (id, logo, website, location_id, active) VALUES (?, ?, ?, ?, ?)",
                    (inst_id, "", None, None, 1),
                )
                inst_id_map[inst_id] = inst_id

            for lang in LANGUAGES:
                cur.execute(
                    """INSERT OR IGNORE INTO institution_translations
                       (institution_id, language, name, short_name, type, description, summary, analogy)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (inst_id, lang, inst_name, inst_name, "", "", "", ""),
                )

            cur.execute(
                """INSERT OR IGNORE INTO information_institutions
                   (information_id, institution_id)
                   VALUES (?, ?)""",
                (inf_rowid, inst_id),
            )

    elif isinstance(inst_field, str):
        inst_name = inst_field.strip()
        if inst_name:
            inst_id = make_id(inst_name)
            if inst_id not in inst_id_map:
                cur.execute(
                    "INSERT INTO institutions (id, logo, website, location_id, active) VALUES (?, ?, ?, ?, ?)",
                    (inst_id, "", None, None, 1),
                )
                inst_id_map[inst_id] = inst_id

            for lang in LANGUAGES:
                cur.execute(
                    """INSERT OR IGNORE INTO institution_translations
                       (institution_id, language, name, short_name, type, description, summary, analogy)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (inst_id, lang, inst_name, inst_name, "", "", "", ""),
                )

            cur.execute(
                """INSERT OR IGNORE INTO information_institutions
                   (information_id, institution_id)
                   VALUES (?, ?)""",
                (inf_rowid, inst_id),
            )

print(f"  Inserted {len(info_data)} information records with translations/tags/links/collabs/institutions")

# ---------------------------------------------------------------------------
# Indexes
# ---------------------------------------------------------------------------
cur.executescript("""
CREATE INDEX idx_info_start ON information(start_date);
CREATE INDEX idx_info_location ON information(location_id);
CREATE INDEX idx_inst_location ON institutions(location_id);
CREATE INDEX idx_trans_info_lang ON information_translations(information_id, language);
CREATE INDEX idx_trans_inst_lang ON institution_translations(institution_id, language);
CREATE INDEX idx_collab_trans_lang ON collaborator_translations(collaborator_id, language);
CREATE INDEX idx_tags_info_lang ON information_tags(information_id, language, tag);
CREATE INDEX idx_links_info ON information_links(information_id, link_key);
CREATE INDEX idx_collabs_info ON information_collaborators(information_id, collaborator_id);
CREATE INDEX idx_insts_info ON information_institutions(information_id, institution_id);
""")

conn.commit()

# ---------------------------------------------------------------------------
# Verification report
# ---------------------------------------------------------------------------
def cnt(t):
    return conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]

report = f"""=== Migration Verification Report ===
Source JSON files:
  - data/locations.json:      {len(locations)} records
  - data/institutions.json:  {len(inst_data)} records
  - data/collaborators.json: {len(collab_data)} records
  - data/information.json:   {len(info_data)} records

SQLite DB: {DB_PATH}

Row counts:
  locations:                      {cnt('locations')}
  institutions:                     {cnt('institutions')}
  institution_translations:         {cnt('institution_translations')}
  collaborators:                    {cnt('collaborators')}
  collaborator_translations:        {cnt('collaborator_translations')}
  information:                      {cnt('information')}
  information_translations:         {cnt('information_translations')}
  information_tags:                 {cnt('information_tags')}
  information_links:                {cnt('information_links')}
  information_collaborators:        {cnt('information_collaborators')}
  information_institutions:         {cnt('information_institutions')}

Sample queries (run in sqlite3 CLI):
  SELECT l.city, l.country, it.name FROM locations l
  JOIN institutions i ON i.location_id = l.id
  JOIN institution_translations it ON it.institution_id = i.id
  WHERE it.language = 'en';

  SELECT it.title, GROUP_CONCAT(DISTINCT t.tag) FROM information_translations it
  JOIN information_tags t ON t.information_id = it.information_id AND t.language = 'en'
  GROUP BY it.information_id;

  SELECT c.name, ct.name, ct.title FROM information_collaborators co
  JOIN collaborators c ON c.id = co.collaborator_id
  JOIN collaborator_translations ct ON ct.collaborator_id = co.collaborator_id AND ct.language = 'en';

  SELECT ii.institution_id, it.name FROM information_institutions ii
  JOIN institution_translations it ON it.institution_id = ii.institution_id AND it.language = 'en';
"""

print(report)
conn.close()
print("Done! Open", DB_PATH)
