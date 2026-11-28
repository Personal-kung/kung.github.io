#!/usr/bin/env python3
"""Migrate portfolio JSON data (data/information.json + auxiliary catalogs) into PostgreSQL."""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any

import psycopg
from psycopg import Connection

SUPPORTED_LANGS = ("en", "es", "zh", "ja")
ONGOING_TOKENS = {"today", "present", "ongoing", "current"}
HONORIFIC_RE = re.compile(r"^(dr|dra|ing|prof|lic|msc|phd)\.?\s+", re.IGNORECASE)


@dataclass
class MigrationStats:
    projects_read: int = 0
    projects_selected: int = 0
    projects_upserted: int = 0
    duplicate_project_ids: int = 0
    languages_upserted: int = 0
    locations_upserted: int = 0
    unmatched_locations: int = 0
    institutions_upserted: int = 0
    unmatched_institutions: int = 0
    inline_institutions: int = 0
    collaborators_upserted: int = 0
    project_translations_upserted: int = 0
    project_institutions_linked: int = 0
    project_collaborators_linked: int = 0
    tags_upserted: int = 0
    project_tags_linked: int = 0
    project_links_inserted: int = 0
    project_images_inserted: int = 0
    missing_images: int = 0
    missing_translations: int = 0
    empty_dates: int = 0
    invalid_dates: int = 0
    warnings: list[str] = field(default_factory=list)


def strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def slugify(text: str, fallback: str = "item") -> str:
    ascii_text = strip_accents(text).lower().strip()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    return slug or fallback


def normalize_person_name(name: str) -> str:
    cleaned = strip_accents(name).lower().strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    while True:
        updated = HONORIFIC_RE.sub("", cleaned)
        if updated == cleaned:
            break
        cleaned = updated.strip()
    return re.sub(r"[^a-z0-9 ]+", "", cleaned).strip()


def load_dotenv(env_path: Path) -> None:
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        os.environ.setdefault(key, val)


def resolve_dsn(explicit_dsn: str | None) -> str:
    if explicit_dsn:
        return explicit_dsn
    if os.environ.get("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    host = os.environ.get("POSTGRES_HOST", "127.0.0.1")
    port = os.environ.get("POSTGRES_PORT", "5432")
    db = os.environ.get("POSTGRES_DB", "portfolio")
    user = os.environ.get("POSTGRES_USER", "portfolio_user")
    password = os.environ.get("POSTGRES_PASSWORD", "portfolio_local_dev_password")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


def parse_date_value(
    raw: Any,
    project_id: int,
    field_name: str,
    stats: MigrationStats,
    logger: logging.Logger,
) -> tuple[date | None, str | None, bool]:
    """Parse M/D/YYYY, YYYY/MM/DD, YYYY-MM-DD, or ongoing tokens safely."""
    if raw is None:
        stats.empty_dates += 1
        return None, None, False

    raw_str = str(raw).strip()
    if raw_str == "":
        stats.empty_dates += 1
        return None, "", False

    if raw_str.lower() in ONGOING_TOKENS:
        return None, raw_str, True

    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y"):
        try:
            parsed = datetime.strptime(raw_str, fmt).date()
            return parsed, raw_str, False
        except ValueError:
            continue

    stats.invalid_dates += 1
    msg = f"Project {project_id}: unrecognized {field_name} date {raw_str!r}; storing raw only"
    stats.warnings.append(msg)
    logger.warning(msg)
    return None, raw_str, False


def get_lang_text(value: Any, lang: str) -> str:
    if isinstance(value, dict):
        v = value.get(lang)
        return str(v).strip() if v is not None else ""
    if isinstance(value, str) and lang == "en":
        return value.strip()
    return ""


def load_json_file(path: Path, required: bool, logger: logging.Logger) -> Any:
    if not path.is_file():
        if required:
            raise FileNotFoundError(f"Required input file not found: {path}")
        logger.warning("Auxiliary file not found (continuing without it): %s", path)
        return []
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def ensure_location(
    conn: Connection,
    location_id: str,
    known_locations: set[str],
    stats: MigrationStats,
    logger: logging.Logger,
    context: str,
) -> None:
    if location_id in known_locations:
        return
    known_locations.add(location_id)
    stats.unmatched_locations += 1
    msg = f"{context}: location {location_id!r} not in locations.json; inserting unverified fallback"
    stats.warnings.append(msg)
    logger.warning(msg)
    conn.execute(
        """
        INSERT INTO locations (id, city, country, lat, lng, is_verified)
        VALUES (%s, %s, NULL, NULL, NULL, FALSE)
        ON CONFLICT (id) DO NOTHING
        """,
        (location_id, location_id),
    )
    stats.locations_upserted += 1


def seed_locations(
    conn: Connection,
    locations_data: list[dict[str, Any]],
    stats: MigrationStats,
) -> set[str]:
    known: set[str] = set()
    for loc in locations_data:
        loc_id = str(loc["id"]).strip()
        conn.execute(
            """
            INSERT INTO locations (id, city, country, lat, lng, is_verified)
            VALUES (%s, %s, %s, %s, %s, TRUE)
            ON CONFLICT (id) DO UPDATE
            SET city = EXCLUDED.city,
                country = EXCLUDED.country,
                lat = EXCLUDED.lat,
                lng = EXCLUDED.lng,
                is_verified = TRUE
            """,
            (
                loc_id,
                loc.get("city"),
                loc.get("country"),
                loc.get("lat"),
                loc.get("lng"),
            ),
        )
        known.add(loc_id)
        stats.locations_upserted += 1
    return known


def seed_institutions(
    conn: Connection,
    institutions_data: list[dict[str, Any]],
    known_locations: set[str],
    stats: MigrationStats,
    logger: logging.Logger,
) -> set[str]:
    known_insts: set[str] = set()
    for inst in institutions_data:
        inst_id = str(inst["id"]).strip()
        raw_loc = inst.get("location")
        loc_id = str(raw_loc).strip() if isinstance(raw_loc, str) and raw_loc.strip() else None
        if loc_id:
            ensure_location(conn, loc_id, known_locations, stats, logger, f"Institution {inst_id!r}")

        conn.execute(
            """
            INSERT INTO institutions (id, location_id, logo, website, color, active, is_from_catalog)
            VALUES (%s, %s, %s, %s, %s, %s, TRUE)
            ON CONFLICT (id) DO UPDATE
            SET location_id = EXCLUDED.location_id,
                logo = EXCLUDED.logo,
                website = EXCLUDED.website,
                color = EXCLUDED.color,
                active = EXCLUDED.active,
                is_from_catalog = TRUE
            """,
            (
                inst_id,
                loc_id,
                inst.get("logo"),
                inst.get("website"),
                inst.get("color"),
                bool(inst.get("active", True)),
            ),
        )
        known_insts.add(inst_id)
        stats.institutions_upserted += 1

        for lang in SUPPORTED_LANGS:
            conn.execute(
                """
                INSERT INTO institution_translations (
                    institution_id, lang, name, short_name, type, description, summary, analogy
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (institution_id, lang) DO UPDATE
                SET name = EXCLUDED.name,
                    short_name = EXCLUDED.short_name,
                    type = EXCLUDED.type,
                    description = EXCLUDED.description,
                    summary = EXCLUDED.summary,
                    analogy = EXCLUDED.analogy
                """,
                (
                    inst_id,
                    lang,
                    get_lang_text(inst.get("name"), lang),
                    get_lang_text(inst.get("shortName"), lang),
                    get_lang_text(inst.get("type"), lang),
                    get_lang_text(inst.get("description"), lang),
                    get_lang_text(inst.get("summary"), lang),
                    get_lang_text(inst.get("analogy"), lang),
                ),
            )
    return known_insts


def ensure_institution(
    conn: Connection,
    raw_inst: Any,
    known_insts: set[str],
    stats: MigrationStats,
    logger: logging.Logger,
    project_id: int,
) -> str | None:
    if raw_inst is None:
        return None

    if isinstance(raw_inst, str):
        inst_id = raw_inst.strip()
        if not inst_id:
            return None
        if inst_id not in known_insts:
            known_insts.add(inst_id)
            stats.unmatched_institutions += 1
            msg = f"Project {project_id}: institution {inst_id!r} not in institutions.json; creating fallback record"
            stats.warnings.append(msg)
            logger.warning(msg)
            conn.execute(
                """
                INSERT INTO institutions (id, active, is_from_catalog)
                VALUES (%s, TRUE, FALSE)
                ON CONFLICT (id) DO NOTHING
                """,
                (inst_id,),
            )
            conn.execute(
                """
                INSERT INTO institution_translations (institution_id, lang, name, short_name)
                VALUES (%s, 'en', %s, %s)
                ON CONFLICT (institution_id, lang) DO NOTHING
                """,
                (inst_id, inst_id, inst_id),
            )
            stats.institutions_upserted += 1
        return inst_id

    if isinstance(raw_inst, dict):
        en_name = get_lang_text(raw_inst, "en") or next(
            (str(v).strip() for v in raw_inst.values() if isinstance(v, str) and v.strip()),
            f"project-{project_id}-institution",
        )
        inst_id = f"inline-{slugify(en_name, f'inst-{project_id}')}"
        if inst_id not in known_insts:
            known_insts.add(inst_id)
            stats.inline_institutions += 1
            msg = f"Project {project_id}: inline dict institution {en_name!r} mapped to {inst_id!r}"
            stats.warnings.append(msg)
            logger.warning(msg)
            conn.execute(
                """
                INSERT INTO institutions (id, active, is_from_catalog)
                VALUES (%s, TRUE, FALSE)
                ON CONFLICT (id) DO NOTHING
                """,
                (inst_id,),
            )
            stats.institutions_upserted += 1
        for lang in SUPPORTED_LANGS:
            val = get_lang_text(raw_inst, lang)
            if val:
                conn.execute(
                    """
                    INSERT INTO institution_translations (institution_id, lang, name, short_name)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (institution_id, lang) DO UPDATE
                    SET name = EXCLUDED.name,
                        short_name = EXCLUDED.short_name
                    """,
                    (inst_id, lang, val, val),
                )
        return inst_id

    msg = f"Project {project_id}: unsupported institution type {type(raw_inst).__name__}"
    stats.warnings.append(msg)
    logger.warning(msg)
    return None


def build_collaborator_index(
    conn: Connection,
    collabs_data: list[dict[str, Any]],
    stats: MigrationStats,
) -> dict[str, int]:
    """Seed collaborators.json profiles and return normalized-name -> collaborator_id index."""
    index: dict[str, int] = {}

    for entry in collabs_data:
        raw_name = entry.get("name")
        if isinstance(raw_name, dict):
            canonical = (
                str(raw_name.get("en") or raw_name.get("es") or next(iter(raw_name.values()), "")).strip()
            )
        else:
            canonical = str(raw_name or "").strip()
        if not canonical:
            continue

        slug = slugify(canonical)
        row = conn.execute(
            """
            INSERT INTO collaborators (slug, canonical_name, image_url, webpage)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (slug) DO UPDATE
            SET canonical_name = EXCLUDED.canonical_name,
                image_url = COALESCE(EXCLUDED.image_url, collaborators.image_url),
                webpage = COALESCE(EXCLUDED.webpage, collaborators.webpage)
            RETURNING id
            """,
            (slug, canonical, entry.get("image_url"), entry.get("webpage")),
        ).fetchone()
        assert row is not None
        collab_id = int(row[0])
        stats.collaborators_upserted += 1

        for lang in SUPPORTED_LANGS:
            lang_name = get_lang_text(raw_name, lang) if isinstance(raw_name, dict) else (canonical if lang == "en" else "")
            title_txt = get_lang_text(entry.get("title"), lang)
            univ_txt = get_lang_text(entry.get("university"), lang)
            branch_txt = get_lang_text(entry.get("branch"), lang)
            country_txt = get_lang_text(entry.get("country"), lang)
            if any((lang_name, title_txt, univ_txt, branch_txt, country_txt)):
                conn.execute(
                    """
                    INSERT INTO collaborator_translations (
                        collaborator_id, lang, name, title, university, branch, country
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (collaborator_id, lang) DO UPDATE
                    SET name = EXCLUDED.name,
                        title = EXCLUDED.title,
                        university = EXCLUDED.university,
                        branch = EXCLUDED.branch,
                        country = EXCLUDED.country
                    """,
                    (collab_id, lang, lang_name, title_txt, univ_txt, branch_txt, country_txt),
                )

        # Register normalized aliases for exact & token matching
        names_to_index = [canonical]
        if isinstance(raw_name, dict):
            names_to_index.extend(str(v) for v in raw_name.values() if isinstance(v, str))
        for candidate in names_to_index:
            norm = normalize_person_name(candidate)
            if norm:
                index[norm] = collab_id
                tokens = norm.split()
                if len(tokens) >= 2:
                    index.setdefault(f"{tokens[0]} {tokens[-1]}", collab_id)
                    if len(tokens) >= 3:
                        # Handle Spanish two-surname names like "Vanessa Lisbeth Quintero Cedeno" -> "vanessa quintero"
                        index.setdefault(f"{tokens[0]} {tokens[-2]}", collab_id)

    return index


def resolve_or_create_collaborator(
    conn: Connection,
    collab_item: Any,
    collab_index: dict[str, int],
    stats: MigrationStats,
) -> tuple[int | None, dict[str, str]]:
    if isinstance(collab_item, str):
        raw_name = collab_item.strip()
        email = None
        orcid = None
        roles: dict[str, str] = {}
    elif isinstance(collab_item, dict):
        raw_name = str(collab_item.get("name") or "").strip()
        email_val = str(collab_item.get("email") or "").strip()
        email = email_val or None
        orcid_val = str(collab_item.get("OrCID") or collab_item.get("orcid") or "").strip()
        orcid = orcid_val or None
        raw_roles = collab_item.get("roles")
        roles = (
            {lang: get_lang_text(raw_roles, lang) for lang in SUPPORTED_LANGS if get_lang_text(raw_roles, lang)}
            if isinstance(raw_roles, dict)
            else {}
        )
    else:
        return None, {}

    if not raw_name:
        return None, {}

    norm = normalize_person_name(raw_name)
    collab_id = collab_index.get(norm)
    if collab_id is None:
        tokens = norm.split()
        if len(tokens) >= 2:
            collab_id = collab_index.get(f"{tokens[0]} {tokens[-1]}")

    if collab_id is not None:
        if email or orcid:
            conn.execute(
                """
                UPDATE collaborators
                SET email = COALESCE(email, %s),
                    orcid = COALESCE(orcid, %s)
                WHERE id = %s
                """,
                (email, orcid, collab_id),
            )
        return collab_id, roles

    slug = slugify(norm or raw_name)
    row = conn.execute(
        """
        INSERT INTO collaborators (slug, canonical_name, email, orcid)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (slug) DO UPDATE
        SET canonical_name = EXCLUDED.canonical_name,
            email = COALESCE(EXCLUDED.email, collaborators.email),
            orcid = COALESCE(EXCLUDED.orcid, collaborators.orcid)
        RETURNING id
        """,
        (slug, raw_name, email, orcid),
    ).fetchone()
    assert row is not None
    collab_id = int(row[0])
    collab_index[norm] = collab_id
    stats.collaborators_upserted += 1
    return collab_id, roles


def deduplicate_projects(
    raw_projects: list[dict[str, Any]],
    stats: MigrationStats,
    logger: logging.Logger,
) -> list[tuple[int, dict[str, Any]]]:
    """Deduplicate projects by legacy id, keeping visible=True (or later) record on conflict."""
    by_id: dict[int, tuple[int, dict[str, Any]]] = {}
    for idx, item in enumerate(raw_projects):
        if "id" not in item or not isinstance(item["id"], int):
            raise ValueError(f"Record at index {idx} has invalid or missing integer 'id': {item.get('id')!r}")
        pid = item["id"]
        if pid in by_id:
            prev_idx, prev_item = by_id[pid]
            stats.duplicate_project_ids += 1
            prev_title = get_lang_text(prev_item.get("title"), "en")
            curr_title = get_lang_text(item.get("title"), "en")
            # Prefer visible=True; if tied, keep the later entry
            keep_curr = bool(item.get("visible")) >= bool(prev_item.get("visible"))
            chosen_idx = idx if keep_curr else prev_idx
            msg = (
                f"Duplicate project id={pid}: index {prev_idx} ({prev_title!r}, visible={prev_item.get('visible')}) "
                f"vs index {idx} ({curr_title!r}, visible={item.get('visible')}); keeping index {chosen_idx}"
            )
            stats.warnings.append(msg)
            logger.warning(msg)
            if keep_curr:
                by_id[pid] = (idx, item)
        else:
            by_id[pid] = (idx, item)
    return list(by_id.values())


def migrate_project(
    conn: Connection,
    source_index: int,
    item: dict[str, Any],
    repo_root: Path,
    known_locations: set[str],
    known_insts: set[str],
    collab_index: dict[str, int],
    stats: MigrationStats,
    logger: logging.Logger,
) -> None:
    pid = int(item["id"])
    en_title = get_lang_text(item.get("title"), "en")
    slug = f"{pid}-{slugify(en_title, f'project-{pid}')}"

    raw_loc = item.get("location")
    loc_id = str(raw_loc).strip() if isinstance(raw_loc, str) and raw_loc.strip() else None
    if loc_id:
        ensure_location(conn, loc_id, known_locations, stats, logger, f"Project {pid}")

    start_date, start_raw, _ = parse_date_value(item.get("start"), pid, "start", stats, logger)
    finish_date, finish_raw, is_ongoing = parse_date_value(item.get("finish"), pid, "finish", stats, logger)

    profile_img = str(item.get("profile_image") or "").strip() or None
    profile_img_exists: bool | None = None
    if profile_img:
        profile_img_exists = (repo_root / profile_img).is_file()
        if not profile_img_exists:
            stats.missing_images += 1
            msg = f"Project {pid}: profile_image path not found on disk: {profile_img}"
            stats.warnings.append(msg)
            logger.warning(msg)

    highlight_raw = item.get("highlight")
    highlight_rank = int(highlight_raw) if isinstance(highlight_raw, int) else None

    financing = str(item.get("financing")).strip() if item.get("financing") is not None else None
    if financing == "":
        financing = None
    product = str(item.get("Product")).strip() if item.get("Product") is not None else None
    if product == "":
        product = None

    conn.execute(
        """
        INSERT INTO projects (
            id, slug, location_id, start_date, start_raw, finish_date, finish_raw,
            is_ongoing, financing, product, highlight_rank, profile_image,
            profile_image_exists, visible, sort_order
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (id) DO UPDATE
        SET slug = EXCLUDED.slug,
            location_id = EXCLUDED.location_id,
            start_date = EXCLUDED.start_date,
            start_raw = EXCLUDED.start_raw,
            finish_date = EXCLUDED.finish_date,
            finish_raw = EXCLUDED.finish_raw,
            is_ongoing = EXCLUDED.is_ongoing,
            financing = EXCLUDED.financing,
            product = EXCLUDED.product,
            highlight_rank = EXCLUDED.highlight_rank,
            profile_image = EXCLUDED.profile_image,
            profile_image_exists = EXCLUDED.profile_image_exists,
            visible = EXCLUDED.visible,
            sort_order = EXCLUDED.sort_order
        """,
        (
            pid,
            slug,
            loc_id,
            start_date,
            start_raw,
            finish_date,
            finish_raw,
            is_ongoing,
            financing,
            product,
            highlight_rank,
            profile_img,
            profile_img_exists,
            bool(item.get("visible", False)),
            source_index,
        ),
    )
    stats.projects_upserted += 1

    # Clear child associations for idempotent re-runs
    for table in (
        "project_translations",
        "project_institutions",
        "project_collaborators",
        "project_tags",
        "project_links",
        "project_images",
    ):
        conn.execute(f"DELETE FROM {table} WHERE project_id = %s", (pid,))

    # Translations
    content = item.get("content") if isinstance(item.get("content"), dict) else {}
    branch_raw = item.get("branch")
    if isinstance(branch_raw, str) and branch_raw.strip():
        logger.debug("Project %s: plain string branch %r mapped to 'en'", pid, branch_raw)

    for lang in SUPPORTED_LANGS:
        title = get_lang_text(item.get("title"), lang)
        summary = get_lang_text(item.get("summary"), lang)
        if not title or not summary:
            stats.missing_translations += 1
            logger.debug("Project %s (%s): missing title or summary", pid, lang)

        problem = get_lang_text(content.get("problem"), lang) or get_lang_text(item.get("problem"), lang)
        approach = get_lang_text(content.get("approach"), lang) or get_lang_text(item.get("approach"), lang)
        outcome = get_lang_text(content.get("outcome"), lang) or get_lang_text(item.get("outcome"), lang)
        quote = get_lang_text(content.get("quote"), lang) or get_lang_text(item.get("quote"), lang)
        details = get_lang_text(content.get("details"), lang) or get_lang_text(item.get("details"), lang)
        branch = get_lang_text(branch_raw, lang)
        participation = get_lang_text(item.get("participation"), lang)
        category = get_lang_text(item.get("category"), lang)

        conn.execute(
            """
            INSERT INTO project_translations (
                project_id, lang, title, summary, category,
                problem, approach, outcome, quote, details, branch, participation
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                pid,
                lang,
                title,
                summary,
                category,
                problem,
                approach,
                outcome,
                quote,
                details,
                branch,
                participation,
            ),
        )
        stats.project_translations_upserted += 1

    # Institutions (single str, list, or inline dict)
    raw_inst = item.get("institution")
    inst_items = raw_inst if isinstance(raw_inst, list) else ([raw_inst] if raw_inst is not None else [])
    seen_insts: set[str] = set()
    for order, entry in enumerate(inst_items):
        inst_id = ensure_institution(conn, entry, known_insts, stats, logger, pid)
        if inst_id and inst_id not in seen_insts:
            seen_insts.add(inst_id)
            conn.execute(
                """
                INSERT INTO project_institutions (project_id, institution_id, sort_order)
                VALUES (%s, %s, %s)
                """,
                (pid, inst_id, order),
            )
            stats.project_institutions_linked += 1

    # Collaborators + localized roles
    raw_collabs = item.get("collaborators")
    if isinstance(raw_collabs, list):
        seen_collabs: set[int] = set()
        for order, c_item in enumerate(raw_collabs):
            collab_id, roles = resolve_or_create_collaborator(conn, c_item, collab_index, stats)
            if collab_id is None or collab_id in seen_collabs:
                continue
            seen_collabs.add(collab_id)
            conn.execute(
                """
                INSERT INTO project_collaborators (project_id, collaborator_id, sort_order)
                VALUES (%s, %s, %s)
                """,
                (pid, collab_id, order),
            )
            stats.project_collaborators_linked += 1
            for lang, role_txt in roles.items():
                conn.execute(
                    """
                    INSERT INTO project_collaborator_roles (project_id, collaborator_id, lang, role)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (pid, collab_id, lang, role_txt),
                )

    # Tags (dict by language, or empty list)
    raw_tags = item.get("tags")
    if isinstance(raw_tags, dict):
        seen_tag_ids: set[int] = set()
        for lang in SUPPORTED_LANGS:
            lang_tags = raw_tags.get(lang)
            if not isinstance(lang_tags, list):
                continue
            for order, tag_val in enumerate(lang_tags):
                tag_name = str(tag_val).strip()
                if not tag_name:
                    continue
                tag_slug = slugify(tag_name, tag_name.lower())
                row = conn.execute(
                    """
                    INSERT INTO tags (lang, slug, name)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (lang, slug) DO UPDATE SET name = EXCLUDED.name
                    RETURNING id
                    """,
                    (lang, tag_slug, tag_name),
                ).fetchone()
                assert row is not None
                tag_id = int(row[0])
                stats.tags_upserted += 1
                if tag_id not in seen_tag_ids:
                    seen_tag_ids.add(tag_id)
                    conn.execute(
                        """
                        INSERT INTO project_tags (project_id, tag_id, sort_order)
                        VALUES (%s, %s, %s)
                        """,
                        (pid, tag_id, order),
                    )
                    stats.project_tags_linked += 1

    # Links
    raw_links = item.get("links")
    if isinstance(raw_links, dict):
        seen_links: set[tuple[str, str]] = set()
        for order, (label, meta) in enumerate(raw_links.items()):
            if not isinstance(meta, dict):
                continue
            url = str(meta.get("url") or "").strip()
            if not url:
                continue
            link_type = str(meta.get("type") or "").strip() or None
            key = (str(label).strip(), url)
            if key in seen_links:
                continue
            seen_links.add(key)
            conn.execute(
                """
                INSERT INTO project_links (project_id, label, url, link_type, sort_order)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (pid, key[0], url, link_type, order),
            )
            stats.project_links_inserted += 1

    # Images (paths only; check existence on disk)
    raw_images = item.get("images")
    if isinstance(raw_images, list):
        seen_imgs: set[str] = set()
        for order, img_val in enumerate(raw_images):
            img_path = str(img_val or "").strip()
            if not img_path or img_path in seen_imgs:
                continue
            seen_imgs.add(img_path)
            exists = (repo_root / img_path).is_file()
            if not exists:
                stats.missing_images += 1
                msg = f"Project {pid}: image path not found on disk: {img_path}"
                stats.warnings.append(msg)
                logger.warning(msg)
            conn.execute(
                """
                INSERT INTO project_images (project_id, file_path, sort_order, file_exists)
                VALUES (%s, %s, %s, %s)
                """,
                (pid, img_path, order, exists),
            )
            stats.project_images_inserted += 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Migrate portfolio JSON files into PostgreSQL.")
    parser.add_argument("--input", default="data/information.json", help="Path to information.json")
    parser.add_argument("--locations", default="data/locations.json", help="Path to locations.json")
    parser.add_argument("--institutions", default="data/institutions.json", help="Path to institutions.json")
    parser.add_argument("--collaborators", default="data/collaborators.json", help="Path to collaborators.json")
    parser.add_argument("--dsn", default=None, help="PostgreSQL DSN (overrides .env / environment)")
    parser.add_argument("--limit", type=int, default=None, help="Migrate only the first N deduplicated projects")
    parser.add_argument("--dry-run", action="store_true", help="Validate and execute inside a rolled-back transaction")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable debug logging")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s: %(message)s",
    )
    logger = logging.getLogger("migrate_portfolio")

    repo_root = Path(__file__).resolve().parent.parent
    load_dotenv(repo_root / ".env")
    dsn = resolve_dsn(args.dsn)

    stats = MigrationStats()

    try:
        raw_projects = load_json_file(repo_root / args.input, required=True, logger=logger)
        locations_data = load_json_file(repo_root / args.locations, required=False, logger=logger)
        institutions_data = load_json_file(repo_root / args.institutions, required=False, logger=logger)
        collaborators_data = load_json_file(repo_root / args.collaborators, required=False, logger=logger)

        if not isinstance(raw_projects, list):
            raise ValueError(f"Expected JSON array in {args.input}, got {type(raw_projects).__name__}")

        stats.projects_read = len(raw_projects)
        deduped = deduplicate_projects(raw_projects, stats, logger)
        if args.limit is not None:
            if args.limit < 0:
                raise ValueError("--limit must be non-negative")
            deduped = deduped[: args.limit]
        stats.projects_selected = len(deduped)

        with psycopg.connect(dsn) as conn:
            with conn.transaction(force_rollback=args.dry_run):
                # Ensure default languages exist
                for sort_idx, (code, name, native, is_def) in enumerate(
                    [
                        ("en", "English", "English", True),
                        ("es", "Spanish", "Español", False),
                        ("zh", "Chinese", "中文", False),
                        ("ja", "Japanese", "日本語", False),
                    ],
                    start=1,
                ):
                    conn.execute(
                        """
                        INSERT INTO languages (code, name, native_name, is_default, sort_order)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (code) DO UPDATE
                        SET name = EXCLUDED.name,
                            native_name = EXCLUDED.native_name,
                            is_default = EXCLUDED.is_default,
                            sort_order = EXCLUDED.sort_order
                        """,
                        (code, name, native, is_def, sort_idx),
                    )
                    stats.languages_upserted += 1

                known_locations = seed_locations(conn, locations_data, stats)
                known_insts = seed_institutions(conn, institutions_data, known_locations, stats, logger)
                collab_index = build_collaborator_index(conn, collaborators_data, stats)

                for source_index, item in deduped:
                    migrate_project(
                        conn,
                        source_index,
                        item,
                        repo_root,
                        known_locations,
                        known_insts,
                        collab_index,
                        stats,
                        logger,
                    )

                if args.dry_run:
                    logger.info("DRY RUN enabled: rolling back transaction (0 rows committed)")

        return _print_summary(stats, dry_run=args.dry_run)

    except Exception as exc:
        logger.error("Migration failed: %s", exc, exc_info=args.verbose)
        return 1


def _print_summary(stats: MigrationStats, dry_run: bool) -> int:
    mode = "DRY-RUN" if dry_run else "COMMITTED"
    print(f"\n=== Migration Summary ({mode}) ===")
    print(f"Source JSON entries read      : {stats.projects_read}")
    print(f"Duplicate project IDs handled : {stats.duplicate_project_ids}")
    print(f"Projects selected             : {stats.projects_selected}")
    print(f"Projects upserted             : {stats.projects_upserted}")
    print(f"Project translations upserted : {stats.project_translations_upserted}")
    print(f"Locations upserted            : {stats.locations_upserted} (unmatched={stats.unmatched_locations})")
    print(
        f"Institutions upserted         : {stats.institutions_upserted} "
        f"(unmatched={stats.unmatched_institutions}, inline={stats.inline_institutions})"
    )
    print(f"Collaborators upserted        : {stats.collaborators_upserted}")
    print(f"Project-institution links     : {stats.project_institutions_linked}")
    print(f"Project-collaborator links    : {stats.project_collaborators_linked}")
    print(f"Project-tag links             : {stats.project_tags_linked}")
    print(f"Project links inserted        : {stats.project_links_inserted}")
    print(f"Project images inserted       : {stats.project_images_inserted} (missing_on_disk={stats.missing_images})")
    print(f"Missing translation fields    : {stats.missing_translations}")
    print(f"Empty dates                   : {stats.empty_dates}")
    print(f"Invalid dates                 : {stats.invalid_dates}")
    print(f"Total warnings                : {len(stats.warnings)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
