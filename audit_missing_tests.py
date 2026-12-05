#!/usr/bin/env python3
"""
Standalone read-only script to audit MATHCOUNTS PDFs on disk against the
`problems` table in MySQL, identifying missing or incomplete tests.

Usage:
  .venv/bin/python audit_missing_tests.py
  .venv/bin/python audit_missing_tests.py --include-countdown
  .venv/bin/python audit_missing_tests.py --pdf-root /home/packj/doc/mathcounts/pdfs/tests
"""

from __future__ import annotations

import argparse
import os
import re
from collections import defaultdict
from pathlib import Path

import sqlalchemy

import db_aws

DEFAULT_PDF_ROOT = "/home/packj/doc/mathcounts/pdfs/tests"
EXPECTED_COUNTS = {
    "sprint": 30,
    "target": 8,
    "team": 10,
}
LEVELS = ("chapter", "school", "state", "national")
FORMATS = ("sprint", "target", "team", "countdown")


def load_env_file() -> None:
    """Load key=value pairs from .env into os.environ if not already set."""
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


def parse_pdf_metadata(path: Path, folder_hint: str) -> dict | None:
    """
    Parse (year, level, format) from a MATHCOUNTS PDF filename.
    Returns None for non-test files like multi-year Warmup/Workout sets.
    """
    name = path.stem
    # Skip multi-year ranges like "2004-2005 Warmup Answers"
    if re.search(r"\b\d{4}\s*-\s*\d{4}\b", name):
        return None

    year_match = re.search(r"\b(19\d{2}|20\d{2})\b", name)
    if not year_match:
        return None
    year = int(year_match.group(1))

    lower = name.lower()
    level = next((lvl for lvl in LEVELS if re.search(rf"\b{lvl}\b", lower)), None)
    if not level:
        return None

    fmt = folder_hint.lower()
    if fmt not in FORMATS:
        fmt = next((f for f in FORMATS if re.search(rf"\b{f}\b", lower)), None)

    return {
        "year": str(year),
        "level": level,
        "format": fmt,
        "filename": path.name,
        "rel_path": f"{folder_hint}/{path.name}",
        "is_complete_bundle": "complete" in lower,
    }


def scan_pdfs(pdf_root: Path) -> tuple[dict, dict, list]:
    """
    Scan test and answer directories.
    Returns:
      tests: {(year, level, format): [meta, ...]}
      answers: {(year, level): [rel_path, ...]}
      unparsed: [rel_path, ...]
    """
    tests = defaultdict(list)
    answers = defaultdict(list)
    unparsed = []

    for fmt in FORMATS:
        subdir = pdf_root / fmt
        if not subdir.is_dir():
            continue
        for pdf in sorted(subdir.glob("*.pdf")):
            meta = parse_pdf_metadata(pdf, fmt)
            if meta is None:
                unparsed.append(f"{fmt}/{pdf.name}")
                continue
            tests[(meta["year"], meta["level"], meta["format"])].append(meta)

    ans_dir = pdf_root / "answers"
    if ans_dir.is_dir():
        for pdf in sorted(ans_dir.glob("*.pdf")):
            meta = parse_pdf_metadata(pdf, "answers")
            if meta is None:
                unparsed.append(f"answers/{pdf.name}")
                continue
            answers[(meta["year"], meta["level"])].append(meta["rel_path"])

    return tests, answers, unparsed


def query_db_summary() -> dict:
    """Query `problems` table grouped by (year, level, format)."""
    engine = db_aws.init_connection_pool()
    sql = sqlalchemy.text("""
        SELECT
            CAST(year AS CHAR) AS year,
            LOWER(TRIM(level)) AS level,
            LOWER(TRIM(format)) AS format,
            COUNT(*) AS cnt,
            MIN(question_number) AS min_q,
            MAX(question_number) AS max_q,
            SUM(CASE WHEN question_ref IS NULL OR TRIM(question_ref) = '' THEN 1 ELSE 0 END) AS missing_q_ref,
            SUM(CASE WHEN answer_ref IS NULL OR TRIM(answer_ref) = '' THEN 1 ELSE 0 END) AS missing_a_ref,
            SUM(CASE WHEN true_answer IS NULL OR TRIM(true_answer) = '' THEN 1 ELSE 0 END) AS missing_true_ans
        FROM problems
        GROUP BY CAST(year AS CHAR), LOWER(TRIM(level)), LOWER(TRIM(format))
    """)
    db_map = {}
    with engine.connect() as conn:
        for row in conn.execute(sql).fetchall():
            m = dict(row._mapping)
            key = (str(m["year"]).strip(), m["level"], m["format"])
            db_map[key] = m
    return db_map


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit missing MATHCOUNTS tests.")
    parser.add_argument("--pdf-root", default=DEFAULT_PDF_ROOT, help="Root directory of test PDFs")
    parser.add_argument(
        "--include-countdown",
        action="store_true",
        help="Include countdown PDFs in the missing tests output",
    )
    args = parser.parse_args()

    load_env_file()
    pdf_root = Path(args.pdf_root)
    if not pdf_root.is_dir():
        raise SystemExit(f"PDF root not found: {pdf_root}")

    tests, answers, unparsed = scan_pdfs(pdf_root)
    db_map = query_db_summary()

    target_formats = ("sprint", "target", "team") + (("countdown",) if args.include_countdown else ())

    missing_tests = []
    incomplete_tests = []
    complete_count = 0

    for key in sorted(tests.keys(), key=lambda k: (int(k[0]), k[1], k[2])):
        year, level, fmt = key
        if fmt not in target_formats:
            continue
        pdf_metas = tests[key]
        ans_files = answers.get((year, level), [])
        db_row = db_map.get(key)

        if db_row is None:
            missing_tests.append((key, pdf_metas, ans_files))
        else:
            expected = EXPECTED_COUNTS.get(fmt)
            if expected and db_row["cnt"] < expected:
                incomplete_tests.append((key, db_row, pdf_metas, ans_files))
            else:
                complete_count += 1

    print("\n" + "=" * 78)
    print("MATHCOUNTS TEST AUDIT REPORT")
    print("=" * 78)
    print(f"PDF root: {pdf_root}")
    print(f"Formats audited: {', '.join(target_formats)}")
    print(f"Already complete in DB: {complete_count}")
    print(f"Missing from DB (0 rows): {len(missing_tests)}")
    print(f"Incomplete in DB (< expected count): {len(incomplete_tests)}")

    if missing_tests:
        print("\n--- MISSING FROM DB (0 rows) ---")
        for (year, level, fmt), pdf_metas, ans_files in missing_tests:
            pdf_str = ", ".join(m["rel_path"] for m in pdf_metas)
            if ans_files:
                ans_str = ", ".join(ans_files)
            elif any(m["is_complete_bundle"] for m in pdf_metas):
                ans_str = "(bundled in COMPLETE pdf)"
            else:
                ans_str = "NO ANSWER PDF FOUND"
            print(f"  {year} {level:<8} {fmt:<7} | PDF: {pdf_str} | Ans: {ans_str}")

    if incomplete_tests:
        print("\n--- INCOMPLETE IN DB ---")
        for (year, level, fmt), db_row, pdf_metas, ans_files in incomplete_tests:
            expected = EXPECTED_COUNTS.get(fmt, "?")
            pdf_str = ", ".join(m["rel_path"] for m in pdf_metas)
            ans_str = ", ".join(ans_files) if ans_files else "NO ANSWER PDF FOUND"
            print(
                f"  {year} {level:<8} {fmt:<7} | DB: {db_row['cnt']}/{expected} "
                f"(q {db_row['min_q']}..{db_row['max_q']}) | PDF: {pdf_str} | Ans: {ans_str}"
            )

    # Check DB rows missing image refs
    missing_refs = [
        (k, v)
        for k, v in sorted(db_map.items(), key=lambda item: (str(item[0][0]), str(item[0][1]), str(item[0][2])))
        if v["missing_q_ref"] > 0 or v["missing_a_ref"] > 0
    ]
    if missing_refs:
        print("\n--- DB TESTS WITH MISSING IMAGE REFS ---")
        for (year, level, fmt), v in missing_refs:
            print(
                f"  {year} {level:<8} {fmt:<7} | total={v['cnt']} "
                f"| missing_q_ref={v['missing_q_ref']} missing_a_ref={v['missing_a_ref']}"
            )

    if unparsed:
        print(f"\n--- SKIPPED / NON-STANDARD FILENAMES ({len(unparsed)}) ---")
        for u in unparsed[:20]:
            print(f"  {u}")
        if len(unparsed) > 20:
            print(f"  ... and {len(unparsed) - 20} more")


if __name__ == "__main__":
    main()
