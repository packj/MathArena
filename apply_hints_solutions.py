#!/usr/bin/env python3
"""
Apply generated AI hints and solutions from hints_solutions_output/hints_solutions.csv
into the `problem_contributions` table.

Runs in DRY-RUN mode by default. Pass --commit to write to the database.

Usage:
  .venv/bin/python3 apply_hints_solutions.py
  .venv/bin/python3 apply_hints_solutions.py --min-confidence medium --commit
  .venv/bin/python3 apply_hints_solutions.py --require-answer-match --commit
"""

import argparse
import csv
import os
from pathlib import Path
from typing import Any, Dict, List, Tuple

import sqlalchemy

CONFIDENCE_RANK = {"high": 3, "medium": 2, "low": 1}
DEFAULT_CSV = Path(__file__).resolve().parent / "hints_solutions_output" / "hints_solutions.csv"
DEFAULT_AI_USERNAME = "MathArena_AI"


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


def load_eligible_rows(
    csv_path: Path,
    min_confidence: str,
    require_answer_match: bool,
) -> Tuple[List[Dict[str, Any]], int, int]:
    min_rank = CONFIDENCE_RANK[min_confidence]
    eligible: List[Dict[str, Any]] = []
    skipped_conf = 0
    skipped_mismatch = 0

    with csv_path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            conf = (row.get("confidence") or "").strip().lower()
            if CONFIDENCE_RANK.get(conf, 0) < min_rank:
                skipped_conf += 1
                continue
            if require_answer_match and row.get("answer_matches") == "no":
                skipped_mismatch += 1
                continue
            if not (row.get("hint") or "").strip() or not (row.get("solution") or "").strip():
                skipped_conf += 1
                continue
            eligible.append(row)

    return eligible, skipped_conf, skipped_mismatch


def main() -> None:
    load_dotenv_into_environ()

    parser = argparse.ArgumentParser(description="Apply generated hints & solutions to problem_contributions.")
    parser.add_argument("--csv", default=str(DEFAULT_CSV))
    parser.add_argument("--min-confidence", choices=["high", "medium", "low"], default="medium")
    parser.add_argument("--require-answer-match", action="store_true", help="Skip rows where answer_matches == 'no'.")
    parser.add_argument("--username", default=DEFAULT_AI_USERNAME)
    parser.add_argument("--hints-only", action="store_true")
    parser.add_argument("--solutions-only", action="store_true")
    parser.add_argument("--replace", action="store_true", help="Replace existing AI contributions for the same problem/type.")
    parser.add_argument("--commit", action="store_true", help="Write changes to the database (default is dry-run).")
    args = parser.parse_args()

    if args.hints_only and args.solutions_only:
        raise ValueError("Cannot pass both --hints-only and --solutions-only.")

    csv_path = Path(args.csv)
    eligible, skipped_conf, skipped_mismatch = load_eligible_rows(
        csv_path, args.min_confidence, args.require_answer_match
    )

    types_to_write: List[str] = []
    if not args.solutions_only:
        types_to_write.append("hint")
    if not args.hints_only:
        types_to_write.append("solution")

    print(
        f"Loaded {len(eligible)} eligible problems from {csv_path} "
        f"(skipped_conf={skipped_conf}, skipped_mismatch={skipped_mismatch}, "
        f"types={types_to_write}, mode={'COMMIT' if args.commit else 'DRY-RUN'})"
    )

    if not args.commit:
        for row in eligible[:5]:
            print(f"  [DRY-RUN] problem_id={row['problem_id']} conf={row['confidence']} ans_match={row.get('answer_matches')}")
        print("Pass --commit to write these contributions to problem_contributions.")
        return

    from db_aws import sql_db
    from utils import ensure_contribution_tables

    inserted = 0
    replaced = 0
    skipped_existing = 0

    with sql_db.connect() as conn:
        ensure_contribution_tables(conn)

        existing_rows = conn.execute(
            sqlalchemy.text(
                "SELECT problem_id, contribution_type FROM problem_contributions WHERE username = :u"
            ),
            {"u": args.username},
        ).fetchall()
        existing_pairs = {(int(r[0]), str(r[1])) for r in existing_rows}

        for row in eligible:
            pid = int(row["problem_id"])
            for ctype in types_to_write:
                content = (row[ctype] or "").strip()
                if (pid, ctype) in existing_pairs:
                    if not args.replace:
                        skipped_existing += 1
                        continue
                    conn.execute(
                        sqlalchemy.text(
                            "DELETE FROM problem_contributions WHERE problem_id = :pid AND username = :u AND contribution_type = :t"
                        ),
                        {"pid": pid, "u": args.username, "t": ctype},
                    )
                    replaced += 1

                conn.execute(
                    sqlalchemy.text(
                        """
                        INSERT INTO problem_contributions (problem_id, username, contribution_type, content, points_awarded)
                        VALUES (:pid, :u, :t, :c, 0)
                        """
                    ),
                    {"pid": pid, "u": args.username, "t": ctype, "c": content},
                )
                inserted += 1

        conn.commit()

    print(f"Done: inserted={inserted}, replaced={replaced}, skipped_existing={skipped_existing}")


if __name__ == "__main__":
    main()
