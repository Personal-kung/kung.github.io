#!/usr/bin/env python3
"""Verify PostgreSQL row counts, foreign key integrity, and sample queries after migration."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import psycopg


def load_dotenv(env_path: Path) -> None:
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def resolve_dsn() -> str:
    if os.environ.get("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    host = os.environ.get("POSTGRES_HOST", "127.0.0.1")
    port = os.environ.get("POSTGRES_PORT", "5432")
    db = os.environ.get("POSTGRES_DB", "portfolio")
    user = os.environ.get("POSTGRES_USER", "portfolio_user")
    password = os.environ.get("POSTGRES_PASSWORD", "portfolio_local_dev_password")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    load_dotenv(repo_root / ".env")
    dsn = resolve_dsn()

    tables = [
        "languages",
        "locations",
        "institutions",
        "institution_translations",
        "collaborators",
        "collaborator_translations",
        "projects",
        "project_translations",
        "project_institutions",
        "project_collaborators",
        "project_collaborator_roles",
        "tags",
        "project_tags",
        "project_links",
        "project_images",
    ]

    with psycopg.connect(dsn) as conn:
        print("=== Table Row Counts ===")
        for table in tables:
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"  {table:<28} {count}")

        print("\n=== Visibility & Date Breakdown ===")
        vis_rows = conn.execute(
            "SELECT visible, COUNT(*) FROM projects GROUP BY visible ORDER BY visible DESC"
        ).fetchall()
        for vis, cnt in vis_rows:
            print(f"  visible={vis}: {cnt}")

        ongoing_cnt = conn.execute("SELECT COUNT(*) FROM projects WHERE is_ongoing = TRUE").fetchone()[0]
        print(f"  ongoing ('today') finish_date: {ongoing_cnt}")

        print("\n=== Sample Query: Top 5 Visible Projects (en) with Institutions & Tag Count ===")
        samples = conn.execute(
            """
            SELECT
                p.id,
                pt.title,
                COALESCE(l.city, p.location_id, '-') AS city,
                COALESCE(p.finish_raw, '-') AS finish_raw,
                COALESCE(STRING_AGG(DISTINCT it.short_name, ', '), '-') AS institutions,
                COUNT(DISTINCT ptag.tag_id) AS tag_count,
                COUNT(DISTINCT pimg.id) AS image_count
            FROM projects p
            JOIN project_translations pt ON pt.project_id = p.id AND pt.lang = 'en'
            LEFT JOIN locations l ON l.id = p.location_id
            LEFT JOIN project_institutions pi ON pi.project_id = p.id
            LEFT JOIN institution_translations it ON it.institution_id = pi.institution_id AND it.lang = 'en'
            LEFT JOIN project_tags ptag ON ptag.project_id = p.id
            LEFT JOIN project_images pimg ON pimg.project_id = p.id
            WHERE p.visible = TRUE
            GROUP BY p.id, pt.title, l.city, p.location_id, p.finish_raw, p.finish_date
            ORDER BY p.finish_date DESC NULLS LAST, p.id DESC
            LIMIT 5
            """
        ).fetchall()
        for row in samples:
            print(f"  id={row[0]} | {row[1]} | city={row[2]} | finish={row[3]} | inst={row[4]} | tags={row[5]} | imgs={row[6]}")

        print("\n=== Integrity Check: Projects missing any of 4 core languages ===")
        missing_lang_rows = conn.execute(
            """
            SELECT p.id, COUNT(pt.lang) AS lang_count
            FROM projects p
            LEFT JOIN project_translations pt ON pt.project_id = p.id
            GROUP BY p.id
            HAVING COUNT(pt.lang) <> 4
            """
        ).fetchall()
        print(f"  Projects with != 4 translation rows: {len(missing_lang_rows)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
