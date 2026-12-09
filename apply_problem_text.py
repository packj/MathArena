#!/usr/bin/env python3
"""
Apply extracted problem text and essential figure descriptions from
problem_text_output/problem_text.csv into `problem_ai_metadata`.

Runs in DRY-RUN mode by default. Pass --commit to write to the database.

Usage:
  .venv/bin/python apply_problem_text.py
  .venv/bin/python apply_problem_text.py --min-confidence medium --commit
"""

import argparse
import csv
import os
from pathlib import Path
from typing import Any, Dict, List, Tuple

import sqlalchemy

CONFIDENCE_RANK = {"high": 3, "medium": 2, "low": 1}
DEFAULT_CSV = Path(__file__).resolve().parent / "problem_text_output" / "problem_text.csv"


def load_dotenv_into_environ() -> None:
    env_path = Path(__file__).resolve().parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


def ensure_ai_metadata_table(conn) -> None:
    conn.execute(
        sqlalchemy.text(
            """
            CREATE TABLE IF NOT EXISTS problem_ai_metadata (
                problem_id INT PRIMARY KEY,
                problem_text TEXT,
                has_essential_figure BOOLEAN NOT NULL DEFAULT FALSE,
                figure_description TEXT,
                confidence VARCHAR(16),
                model VARCHAR(64),
                notes TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
            """
        )
    )


def load_eligible_rows(csv_path: Path, min_confidence: str) -> Tuple[List[Dict[str, Any]], int, int]:
    min_rank = CONFIDENCE_RANK[min_confidence]
    eligible: List[Dict[str, Any]] = []
    skipped_low = 0
    skipped_err = 0

    with csv_path.open("r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            conf = (row.get("confidence") or "").strip().lower()
            text = (row.get("problem_text") or "").strip()
            if conf == "error" or not text:
                skipped_err += 1
                continue
            if CONFIDENCE_RANK.get(conf, 0) < min_rank:
                skipped_low += 1
                continue
            has_fig = str(row.get("has_essential_figure", "")).strip().lower() in ("true", "1", "yes")
            eligible.append({
                "problem_id": int(row["problem_id"]),
                "problem_text": text,
                "has_essential_figure": has_fig,
                "figure_description": (row.get("figure_description") or "").strip() if has_fig else "",
                "confidence": conf,
                "notes": (row.get("notes") or "").strip(),
            })
    return eligible, skipped_low, skipped_err


def main() -> None:
    load_dotenv_into_environ()

    parser = argparse.ArgumentParser(description="Apply extracted problem text to problem_ai_metadata.")
    parser.add_argument("--csv", default=str(DEFAULT_CSV))
    parser.add_argument("--min-confidence", choices=["high", "medium", "low"], default="medium")
    parser.add_argument("--model", default="gemini-2.5-flash")
    parser.add_argument("--commit", action="store_true", help="Actually write to RDS (default is dry-run).")
    args = parser.parse_args()

    csv_path = Path(args.csv)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    eligible, skipped_low, skipped_err = load_eligible_rows(csv_path, args.min_confidence)
    print(f"Loaded {len(eligible)} eligible rows (min_confidence={args.min_confidence}, skipped_low={skipped_low}, skipped_err={skipped_err}).")

    if not args.commit:
        print("DRY-RUN mode (pass --commit to write to database).")
        return

    import db_aws
    db_aws.init_connection_pool()

    with db_aws.sql_db.connect() as conn:
        ensure_ai_metadata_table(conn)
        for item in eligible:
            conn.execute(
                sqlalchemy.text(
                    """
                    INSERT INTO problem_ai_metadata
                        (problem_id, problem_text, has_essential_figure, figure_description, confidence, model, notes)
                    VALUES
                        (:problem_id, :problem_text, :has_essential_figure, :figure_description, :confidence, :model, :notes)
                    ON DUPLICATE KEY UPDATE
                        problem_text = VALUES(problem_text),
                        has_essential_figure = VALUES(has_essential_figure),
                        figure_description = VALUES(figure_description),
                        confidence = VALUES(confidence),
                        model = VALUES(model),
                        notes = VALUES(notes)
                    """
                ),
                {**item, "model": args.model},
            )
        conn.commit()
    print(f"Committed {len(eligible)} rows to problem_ai_metadata.")


if __name__ == "__main__":
    main()
