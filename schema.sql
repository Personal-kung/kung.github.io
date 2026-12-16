-- Relational database schema for kung.github.io
-- Generated from data/locations.json, data/institutions.json,
-- data/collaborators.json, and data/information.json
--
-- To regenerate:
--   python3 scripts/migrate_json_to_sqlite.py
--
-- Table layout:
--   locations                     — cities with lat/lng (id PK)
--   institutions                  — institution metadata (id PK)
--   institution_translations      — multilingual institution fields
--   collaborators                 — collaborator contact info
--   collaborator_translations     — multilingual collaborator fields
--   information                   — main project/event records
--   information_translations      — multilingual title/summary/category
--   information_tags              — many-to-many tags per info item + language
--   information_links             — key/value links per info item
--   information_collaborators     — many-to-many info-collab links + role
--   information_institutions      — many-to-many info-institution links

CREATE TABLE locations (
    id TEXT PRIMARY KEY,
    city TEXT NOT NULL,
    country TEXT NOT NULL,
    lat REAL,
    lng REAL
);

CREATE TABLE institutions (
    id TEXT PRIMARY KEY,
    logo TEXT,
    website TEXT,
    location_id TEXT REFERENCES locations(id),
    active INTEGER NOT NULL DEFAULT 1
);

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

CREATE TABLE collaborators (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    image_url TEXT,
    webpage TEXT
);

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

CREATE TABLE information_tags (
    information_id INTEGER REFERENCES information(id),
    language TEXT NOT NULL,
    tag TEXT NOT NULL,
    PRIMARY KEY (information_id, language, tag)
);

CREATE TABLE information_links (
    information_id INTEGER REFERENCES information(id),
    link_key TEXT,
    link_value TEXT,
    link_type TEXT,
    PRIMARY KEY (information_id, link_key)
);

CREATE TABLE information_collaborators (
    information_id INTEGER REFERENCES information(id),
    collaborator_id INTEGER REFERENCES collaborators(id),
    role TEXT,
    PRIMARY KEY (information_id, collaborator_id)
);

CREATE TABLE information_institutions (
    information_id INTEGER REFERENCES information(id),
    institution_id TEXT REFERENCES institutions(id),
    PRIMARY KEY (information_id, institution_id)
);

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
