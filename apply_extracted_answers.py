#!/usr/bin/env python3
"""
Standalone script to apply extracted answers from extraction_output/extracted_answers.csv
(plus verified benchmark corrections) to the `problems` table.

Runs in DRY-RUN mode by default. Pass --commit to actually update the database.
Can be run both locally and on the AWS EC2 production environment.

Usage:
  .venv/bin/python apply_extracted_answers.py
  .venv/bin/python apply_extracted_answers.py --commit
  .venv/bin/python apply_extracted_answers.py --min-confidence medium --commit
"""

import argparse
import csv
from pathlib import Path

import sqlalchemy

import db_aws

# Verified corrections discovered during benchmarking (applied even if true_answer is non-empty)
BENCHMARK_CORRECTIONS = {
    1195: "14",
    2016: "11/2",
}

CONFIDENCE_RANK = {
    "high": 3,
    "medium": 2,
    "low": 1,
}


def load_csv_rows(csv_path: Path, min_confidence: str):
    min_rank = CONFIDENCE_RANK[min_confidence]
    eligible = []
    skipped_low_conf = 0
    skipped_empty = 0

    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pid = int(row["problem_id"])
            ans = (row.get("extracted_answer") or "").strip()
            conf = (row.get("confidence") or "").strip().lower()
            if not ans or conf == "error":
                skipped_empty += 1
                continue
            if CONFIDENCE_RANK.get(conf, 0) < min_rank:
                skipped_low_conf += 1
                continue
            eligible.append((pid, ans, conf))

    return eligible, skipped_low_conf, skipped_empty


def main():
    parser = argparse.ArgumentParser(description="Apply extracted answers to problems.true_answer.")
    parser.add_argument("--csv", default="extraction_output/extracted_answers.csv", help="Path to extracted_answers.csv")
    parser.add_argument("--min-confidence", choices=["high", "medium", "low"], default="high")
    parser.add_argument("--commit", action="store_true", help="Actually write updates to the database (default: dry-run)")
    args = parser.parse_args()

    csv_path = Path(args.csv)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    eligible, skipped_low_conf, skipped_empty = load_csv_rows(csv_path, args.min_confidence)
    print(f"Loaded {csv_path}: {len(eligible)} eligible rows (min_confidence={args.min_confidence}), "
          f"{skipped_low_conf} below confidence threshold, {skipped_empty} empty/error.")

    db_aws.init_connection_pool()
    with db_aws.sql_db.connect() as conn:
        # Fetch current true_answer for all relevant IDs
        all_ids = {pid for pid, _, _ in eligible} | set(BENCHMARK_CORRECTIONS.keys())
        existing = {}
        if all_ids:
            # Query in chunks to avoid overly large IN clauses
            id_list = sorted(all_ids)
            for i in range(0, len(id_list), 500):
                chunk = id_list[i:i + 500]
                placeholders = ", ".join(f":id_{j}" for j in range(len(chunk)))
                params = {f"id_{j}": val for j, val in enumerate(chunk)}
                rows = conn.execute(
                    sqlalchemy.text(f"SELECT id, true_answer FROM problems WHERE id IN ({placeholders})"),
                    params,
                ).fetchall()
                for r in rows:
                    existing[int(r[0])] = (r[1] or "").strip()

        to_update = []
        already_populated = 0
        missing_in_db = 0

        for pid, ans, conf in eligible:
            if pid not in existing:
                missing_in_db += 1
                continue
            if existing[pid]:
                already_populated += 1
                continue
            to_update.append((pid, ans, f"extracted ({conf})"))

        for pid, corrected_ans in BENCHMARK_CORRECTIONS.items():
            if pid in existing and existing[pid] != corrected_ans:
                to_update.append((pid, corrected_ans, f"benchmark correction (was {existing[pid]!r})"))

        print(f"Already populated in DB (skipped): {already_populated}")
        if missing_in_db:
            print(f"IDs not found in DB (skipped): {missing_in_db}")
        print(f"Rows to update: {len(to_update)}")

        for pid, ans, reason in to_update[:15]:
            print(f"  id={pid} -> {ans!r} [{reason}]")
        if len(to_update) > 15:
            print(f"  ... and {len(to_update) - 15} more")

        if not args.commit:
            print("\nDRY-RUN complete. No database changes were made. Re-run with --commit to apply.")
            return

        updated = 0
        for pid, ans, _ in to_update:
            conn.execute(
                sqlalchemy.text("UPDATE problems SET true_answer = :ans WHERE id = :pid"),
                {"ans": ans, "pid": pid},
            )
            updated += 1
        conn.commit()
        print(f"\nCommitted {updated} updates to problems.true_answer.")


if __name__ == "__main__":
    main()
