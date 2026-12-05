#!/usr/bin/env python3
"""
Export all rows from the local `problems` table into an idempotent SQL file
(`problems_sync.sql`) keyed by (year, level, format, question_number) rather than `id`.

Usage:
  .venv/bin/python export_problems_sync.py
  # Then on production:
  # mysql -h <prod_host> -u <prod_user> -p <prod_db> < problems_sync.sql
"""

from __future__ import annotations

from pathlib import Path
import sqlalchemy
import db_aws

COLS = [
    "classification",
    "link",
    "tags",
    "question_ref",
    "answer_ref",
    "year",
    "level",
    "format",
    "question_number",
    "true_answer",
    "accepted_answers",
]


def sql_literal(val) -> str:
    if val is None:
        return "NULL"
    if isinstance(val, int):
        return str(val)
    s = str(val)
    s = (
        s.replace("\\", "\\\\")
        .replace("'", "\\'")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\x00", "")
    )
    return f"'{s}'"


def main() -> None:
    engine = db_aws.init_connection_pool()
    col_list = ", ".join(COLS)
    with engine.connect() as conn:
        rows = conn.execute(
            sqlalchemy.text(f"SELECT {col_list} FROM problems ORDER BY id")
        ).fetchall()

    out_path = Path(__file__).resolve().parent / "problems_sync.sql"
    lines = [
        "-- Idempotent sync of `problems` table keyed by (year, level, format, question_number)",
        "START TRANSACTION;",
    ]

    for r in rows:
        m = r._mapping
        vals = ", ".join(sql_literal(m[c]) for c in COLS)
        y_lit = sql_literal(str(m["year"]).strip())
        l_lit = sql_literal(str(m["level"]).strip().lower())
        f_lit = sql_literal(str(m["format"]).strip().lower())
        q_lit = int(m["question_number"])
        lines.append(
            f"INSERT INTO problems ({col_list}) "
            f"SELECT {vals} FROM DUAL "
            f"WHERE NOT EXISTS ("
            f"SELECT 1 FROM problems p "
            f"WHERE CAST(p.year AS CHAR) = {y_lit} "
            f"AND LOWER(TRIM(p.level)) = {l_lit} "
            f"AND LOWER(TRIM(p.format)) = {f_lit} "
            f"AND p.question_number = {q_lit}"
            f");"
        )

    lines.append("COMMIT;")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {out_path}")


if __name__ == "__main__":
    main()
