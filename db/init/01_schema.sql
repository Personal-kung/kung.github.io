-- Normalized, extensible PostgreSQL schema for personal portfolio data
-- Idempotent: safe to run on fresh container initialization or re-apply manually.

BEGIN;

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 1. Supported languages (extensible without schema changes)
CREATE TABLE IF NOT EXISTS languages (
    code        TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    native_name TEXT NOT NULL,
    is_default  BOOLEAN NOT NULL DEFAULT FALSE,
    sort_order  INTEGER NOT NULL DEFAULT 0
);

INSERT INTO languages (code, name, native_name, is_default, sort_order)
VALUES
    ('en', 'English',  'English',  TRUE,  1),
    ('es', 'Spanish',  'Español',  FALSE, 2),
    ('zh', 'Chinese',  '中文',     FALSE, 3),
    ('ja', 'Japanese', '日本語',   FALSE, 4)
ON CONFLICT (code) DO UPDATE
SET
    name        = EXCLUDED.name,
    native_name = EXCLUDED.native_name,
    is_default  = EXCLUDED.is_default,
    sort_order  = EXCLUDED.sort_order;

-- 2. Geographic locations
CREATE TABLE IF NOT EXISTS locations (
    id          TEXT PRIMARY KEY,
    city        TEXT,
    country     TEXT,
    lat         DOUBLE PRECISION,
    lng         DOUBLE PRECISION,
    is_verified BOOLEAN NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

DROP TRIGGER IF EXISTS trg_locations_updated_at ON locations;
CREATE TRIGGER trg_locations_updated_at
    BEFORE UPDATE ON locations
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- 3. Institutions & multilingual metadata
CREATE TABLE IF NOT EXISTS institutions (
    id              TEXT PRIMARY KEY,
    location_id     TEXT REFERENCES locations(id) ON UPDATE CASCADE ON DELETE SET NULL,
    logo            TEXT,
    website         TEXT,
    color           TEXT,
    active          BOOLEAN NOT NULL DEFAULT TRUE,
    is_from_catalog BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

DROP TRIGGER IF EXISTS trg_institutions_updated_at ON institutions;
CREATE TRIGGER trg_institutions_updated_at
    BEFORE UPDATE ON institutions
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE IF NOT EXISTS institution_translations (
    institution_id TEXT NOT NULL REFERENCES institutions(id) ON DELETE CASCADE,
    lang           TEXT NOT NULL REFERENCES languages(code) ON UPDATE CASCADE ON DELETE RESTRICT,
    name           TEXT NOT NULL DEFAULT '',
    short_name     TEXT NOT NULL DEFAULT '',
    type           TEXT NOT NULL DEFAULT '',
    description    TEXT NOT NULL DEFAULT '',
    summary        TEXT NOT NULL DEFAULT '',
    analogy        TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (institution_id, lang)
);

-- 4. Collaborators & multilingual profile details
CREATE TABLE IF NOT EXISTS collaborators (
    id             SERIAL PRIMARY KEY,
    slug           TEXT NOT NULL UNIQUE,
    canonical_name TEXT NOT NULL,
    email          TEXT,
    orcid          TEXT,
    image_url      TEXT,
    webpage        TEXT,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

DROP TRIGGER IF EXISTS trg_collaborators_updated_at ON collaborators;
CREATE TRIGGER trg_collaborators_updated_at
    BEFORE UPDATE ON collaborators
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE IF NOT EXISTS collaborator_translations (
    collaborator_id INTEGER NOT NULL REFERENCES collaborators(id) ON DELETE CASCADE,
    lang            TEXT NOT NULL REFERENCES languages(code) ON UPDATE CASCADE ON DELETE RESTRICT,
    name            TEXT NOT NULL DEFAULT '',
    title           TEXT NOT NULL DEFAULT '',
    university      TEXT NOT NULL DEFAULT '',
    branch          TEXT NOT NULL DEFAULT '',
    country         TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (collaborator_id, lang)
);

-- 5. Core projects table (preserves exact legacy IDs)
CREATE TABLE IF NOT EXISTS projects (
    id                   INTEGER PRIMARY KEY,
    slug                 TEXT NOT NULL UNIQUE,
    location_id          TEXT REFERENCES locations(id) ON UPDATE CASCADE ON DELETE SET NULL,
    start_date           DATE,
    start_raw            TEXT,
    finish_date          DATE,
    finish_raw           TEXT,
    is_ongoing           BOOLEAN NOT NULL DEFAULT FALSE,
    financing            TEXT,
    product              TEXT,
    highlight_rank       INTEGER,
    profile_image        TEXT,
    profile_image_exists BOOLEAN,
    visible              BOOLEAN NOT NULL DEFAULT FALSE,
    sort_order           INTEGER NOT NULL DEFAULT 0,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

DROP TRIGGER IF EXISTS trg_projects_updated_at ON projects;
CREATE TRIGGER trg_projects_updated_at
    BEFORE UPDATE ON projects
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- 6. Multilingual project content
CREATE TABLE IF NOT EXISTS project_translations (
    project_id    INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    lang          TEXT NOT NULL REFERENCES languages(code) ON UPDATE CASCADE ON DELETE RESTRICT,
    title         TEXT NOT NULL DEFAULT '',
    summary       TEXT NOT NULL DEFAULT '',
    category      TEXT NOT NULL DEFAULT '',
    problem       TEXT NOT NULL DEFAULT '',
    approach      TEXT NOT NULL DEFAULT '',
    outcome       TEXT NOT NULL DEFAULT '',
    quote         TEXT NOT NULL DEFAULT '',
    details       TEXT NOT NULL DEFAULT '',
    branch        TEXT NOT NULL DEFAULT '',
    participation TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (project_id, lang)
);

-- 7. Project <-> Institution M:N junction
CREATE TABLE IF NOT EXISTS project_institutions (
    project_id     INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    institution_id TEXT NOT NULL REFERENCES institutions(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    sort_order     INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (project_id, institution_id)
);

-- 8. Project <-> Collaborator M:N junction + localized project roles
CREATE TABLE IF NOT EXISTS project_collaborators (
    project_id      INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    collaborator_id INTEGER NOT NULL REFERENCES collaborators(id) ON DELETE CASCADE,
    sort_order      INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (project_id, collaborator_id)
);

CREATE TABLE IF NOT EXISTS project_collaborator_roles (
    project_id      INTEGER NOT NULL,
    collaborator_id INTEGER NOT NULL,
    lang            TEXT NOT NULL REFERENCES languages(code) ON UPDATE CASCADE ON DELETE RESTRICT,
    role            TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (project_id, collaborator_id, lang),
    FOREIGN KEY (project_id, collaborator_id)
        REFERENCES project_collaborators(project_id, collaborator_id)
        ON DELETE CASCADE
);

-- 9. Localized tags & junction
CREATE TABLE IF NOT EXISTS tags (
    id   SERIAL PRIMARY KEY,
    lang TEXT NOT NULL REFERENCES languages(code) ON UPDATE CASCADE ON DELETE RESTRICT,
    slug TEXT NOT NULL,
    name TEXT NOT NULL,
    UNIQUE (lang, slug)
);

CREATE TABLE IF NOT EXISTS project_tags (
    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    tag_id     INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    sort_order INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (project_id, tag_id)
);

-- 10. Project links
CREATE TABLE IF NOT EXISTS project_links (
    id         SERIAL PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    label      TEXT NOT NULL,
    url        TEXT NOT NULL,
    link_type  TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0,
    UNIQUE (project_id, label, url)
);

-- 11. Project media/image references (paths/keys only; no binary BLOBs)
CREATE TABLE IF NOT EXISTS project_images (
    id          SERIAL PRIMARY KEY,
    project_id  INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    file_path   TEXT NOT NULL,
    sort_order  INTEGER NOT NULL DEFAULT 0,
    file_exists BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE (project_id, file_path)
);

-- Indexes for common read paths
CREATE INDEX IF NOT EXISTS idx_projects_visible_sort ON projects (visible, sort_order, finish_date DESC NULLS LAST);
CREATE INDEX IF NOT EXISTS idx_projects_location_id ON projects (location_id);
CREATE INDEX IF NOT EXISTS idx_project_translations_lang ON project_translations (lang);
CREATE INDEX IF NOT EXISTS idx_project_institutions_inst ON project_institutions (institution_id);
CREATE INDEX IF NOT EXISTS idx_project_collaborators_collab ON project_collaborators (collaborator_id);
CREATE INDEX IF NOT EXISTS idx_project_tags_tag ON project_tags (tag_id);
CREATE INDEX IF NOT EXISTS idx_tags_lang_slug ON tags (lang, slug);
CREATE INDEX IF NOT EXISTS idx_project_links_project ON project_links (project_id, sort_order);
CREATE INDEX IF NOT EXISTS idx_project_images_project ON project_images (project_id, sort_order);

COMMIT;
