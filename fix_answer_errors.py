#!/usr/bin/env python3
"""
Fix known true_answer errors in the `problems` table, keyed by `question_ref`
so the script is safe to run against both local and production databases.

Usage:
  .venv/bin/python3 fix_answer_errors.py --dry-run
  .venv/bin/python3 fix_answer_errors.py
"""

import argparse
from typing import List, Tuple

import sqlalchemy
from db_aws import sql_db

# List of (question_ref, corrected_true_answer, note)
ANSWER_FIXES: List[Tuple[str, str, str]] = [
    (
        "cards/sprint_2002_school_Question0013.png",
        "957",
        "956 is not divisible by 33; greatest 3-digit multiple of 33 with distinct digits is 957",
    ),
    (
        "cards/sprint_2002_school_Question0014.png",
        "72",
        "79 cannot be divided into two equal whole-number piles; correct answer is 72",
    ),
    (
        "cards/sprint_2009_school_Question0030.png",
        "0",
        "Correct answer is 0, not 30",
    ),
    (
        "cards/team_2014_chapter_Question0010.png",
        "5/3",
        "Correct answer is 5/3, not 2/3",
    ),
    (
        "cards/sprint_2024_school_Question0021.png",
        "0",
        "Correct answer is 0, not 21",
    ),
    (
        "cards/sprint_2009_school_Question0029.png",
        "1 12/13",
        "Problem asks for a mixed number: 1 12/13 (equivalent to 25/13)",
    ),
    (
        "cards/team_2024_chapter_Question0009.png",
        "2 1/7",
        "Problem asks for a mixed number: 2 1/7 (equivalent to 15/7)",
    ),
    (
        "cards/sprint_2014_state_Question0004.png",
        "1/3",
        "Question asks for k where area is k*pi, so k = 1/3 (remove extraneous pi)",
    ),
    (
        "cards/sprint_2004_chapter_Question0023.png",
        "C",
        "Remove extraneous '(scenario)' label from true_answer",
    ),
    (
        "cards/target_2004_chapter_Question0008.png",
        "C",
        "Remove extraneous '(quarter)' label from true_answer",
    ),
    (
        "cards/sprint_2002_state_Question0020.png",
        "B",
        "Remove extraneous '(row)' label from true_answer",
    ),
    (
        "cards/sprint_2008_chapter_Question0013.png",
        "1.05",
        "Remove '$' unit from true_answer",
    ),
    (
        "cards/sprint_2015_chapter_Question0011.png",
        "1600",
        "Remove '$' unit from true_answer",
    ),
    (
        "cards/sprint_2004_state_Question0018.png",
        "4",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/sprint_2006_chapter_Question0020.png",
        "28",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/target_2007_chapter_Question0005.png",
        "44",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/sprint_2010_school_Question0017.png",
        "32",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/target_2010_school_Question0004.png",
        "23",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/sprint_2011_school_Question0019.png",
        "36",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/target_2011_school_Question0004.png",
        "20",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/target_2014_school_Question0005.png",
        "6.25",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/sprint_2022_state_Question0014.png",
        "86",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/sprint_2024_school_Question0015.png",
        "30",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/sprint_2024_school_Question0008.png",
        "11",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/target_2024_school_Question0005.png",
        "9.34",
        "Remove '%' unit from true_answer",
    ),
    (
        "cards/sprint_2003_chapter_Question0020.png",
        "-12",
        "Least quotient 6 / (-1/2) = -12; true_answer was missing the negative sign",
    ),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Fix known true_answer errors by question_ref.")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without committing.")
    args = parser.parse_args()

    if sql_db is None:
        raise RuntimeError("sql_db is not initialized; check config.yaml and MATHARENA_DB_PASSWORD.")

    updated = 0
    already_ok = 0
    not_found = 0

    with sql_db.begin() as conn:
        for question_ref, new_answer, note in ANSWER_FIXES:
            rows = conn.execute(
                sqlalchemy.text(
                    "SELECT id, true_answer FROM problems WHERE question_ref = :qref"
                ),
                {"qref": question_ref},
            ).fetchall()

            if not rows:
                print(f"[NOT FOUND] {question_ref}")
                not_found += 1
                continue

            for row in rows:
                pid, old_answer = row[0], row[1]
                if str(old_answer or "").strip() == new_answer:
                    print(f"[OK] id={pid} {question_ref} already {new_answer!r}")
                    already_ok += 1
                    continue

                if args.dry_run:
                    print(
                        f"[DRY-RUN] id={pid} {question_ref}: "
                        f"{old_answer!r} -> {new_answer!r} ({note})"
                    )
                else:
                    conn.execute(
                        sqlalchemy.text(
                            "UPDATE problems SET true_answer = :ans WHERE id = :id"
                        ),
                        {"ans": new_answer, "id": pid},
                    )
                    print(
                        f"[UPDATED] id={pid} {question_ref}: "
                        f"{old_answer!r} -> {new_answer!r} ({note})"
                    )
                updated += 1

        if args.dry_run:
            conn.rollback()

    print(
        f"\nSummary (dry_run={args.dry_run}): "
        f"updated={updated}, already_ok={already_ok}, not_found={not_found}"
    )


if __name__ == "__main__":
    main()
