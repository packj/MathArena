#!/usr/bin/env python3
"""
Standalone script to apply extracted canonical classifications and Level-2 subtopics
from topic_tagging_output/topic_tags.csv to `problems` and `problem_topics`.

Runs in DRY-RUN mode by default. Pass --commit to actually update the database.

Usage:
  .venv/bin/python apply_topic_tags.py
  .venv/bin/python apply_topic_tags.py --min-confidence medium --commit
"""

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

import sqlalchemy

CONFIDENCE_RANK = {"high": 3, "medium": 2, "low": 1}
DEFAULT_V2_TREE = Path(__file__).resolve().parent / "topic_tree_v2.json"
DEFAULT_V2_CSV = Path("topic_categorization_v2_output/categorization.csv")


def load_v2_taxonomy(tree_path: Path = DEFAULT_V2_TREE) -> Dict[str, Any]:
    """Load recursive v2 taxonomy from topic_tree_v2.json."""
    data = json.loads(Path(tree_path).read_text(encoding="utf-8"))
    valid_classifications: Set[str] = set()
    leaf_to_cls: Dict[str, str] = {}

    def _walk(node: Dict[str, Any], top_cls: str) -> None:
        children = node.get("children") or []
        if not children:
            leaf_to_cls[node["id"]] = top_cls
        else:
            for ch in children:
                _walk(ch, top_cls)

    for top in data.get("topics", []):
        top_cls = top["db_classification"]
        valid_classifications.add(top_cls)
        _walk(top, top_cls)

    return {
        "valid_classifications": valid_classifications,
        "subtopic_to_parent": leaf_to_cls,
    }


def load_eligible_topic_rows(
    csv_path: Path, min_confidence: str, taxonomy: Dict[str, Any]
) -> Tuple[List[Dict[str, Any]], int, int]:
    """Load and validate CSV rows (v1 or v2 format) meeting the confidence threshold."""
    min_rank = CONFIDENCE_RANK[min_confidence]
    valid_cls = taxonomy["valid_classifications"]
    valid_subs = taxonomy["subtopic_to_parent"]

    eligible: List[Dict[str, Any]] = []
    skipped_low_conf = 0
    skipped_invalid = 0

    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = set(reader.fieldnames or [])
        is_v2 = "leaf_id" in fieldnames

        for row in reader:
            pid = int(row["problem_id"])
            conf = (row.get("confidence") or "").strip().lower()

            if is_v2:
                cls_val = (row.get("classification") or "").strip()
                leaf_id = (row.get("leaf_id") or "").strip()
                sec_id = (row.get("secondary_leaf_id") or "").strip()
                subs = [s for s in (leaf_id, sec_id) if s and s in valid_subs]
                if sec_id and sec_id == leaf_id:
                    subs = [leaf_id] if leaf_id in valid_subs else []
            else:
                cls_val = (row.get("predicted_classification") or "").strip()
                try:
                    subs = json.loads(row.get("subtopics") or "[]")
                except Exception:
                    subs = []
                subs = [s for s in subs if s in valid_subs]

            if not subs or cls_val not in valid_cls or conf == "error":
                skipped_invalid += 1
                continue
            if CONFIDENCE_RANK.get(conf, 0) < min_rank:
                skipped_low_conf += 1
                continue

            eligible.append({
                "problem_id": pid,
                "question_ref": (row.get("question_ref") or "").strip(),
                "classification": cls_val,
                "subtopics": subs,
                "confidence": conf,
            })

    return eligible, skipped_low_conf, skipped_invalid


def apply_rows_to_db(
    conn,
    eligible: List[Dict[str, Any]],
    overwrite_classification: bool = False,
    match_by: str = "id",
) -> Dict[str, int]:
    """Apply eligible topic rows to `problems` and `problem_topics`."""
    updated_cls = 0
    updated_sub = 0
    not_found = 0

    for item in eligible:
        new_cls = item["classification"]
        subs = item["subtopics"]

        if match_by == "question_ref":
            qref = item.get("question_ref", "")
            if not qref:
                not_found += 1
                continue
            row = conn.execute(
                sqlalchemy.text("SELECT id, classification FROM problems WHERE question_ref = :qref"),
                {"qref": qref},
            ).fetchone()
            if not row:
                not_found += 1
                continue
            pid = int(row[0])
            existing_cls = (row[1] or "").strip()
        else:
            pid = item["problem_id"]
            row = conn.execute(
                sqlalchemy.text("SELECT classification FROM problems WHERE id = :pid"),
                {"pid": pid},
            ).fetchone()
            if not row:
                not_found += 1
                continue
            existing_cls = (row[0] or "").strip()

        if overwrite_classification or not existing_cls or existing_cls.lower() == "none":
            conn.execute(
                sqlalchemy.text(
                    "UPDATE problems SET classification = :cls, subtopics = :subs WHERE id = :pid"
                ),
                {"cls": new_cls, "subs": json.dumps(subs), "pid": pid},
            )
            updated_cls += 1
        else:
            conn.execute(
                sqlalchemy.text("UPDATE problems SET subtopics = :subs WHERE id = :pid"),
                {"subs": json.dumps(subs), "pid": pid},
            )
        updated_sub += 1

        conn.execute(
            sqlalchemy.text("DELETE FROM problem_topics WHERE problem_id = :pid"),
            {"pid": pid},
        )
        for idx, sid in enumerate(subs):
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO problem_topics (problem_id, topic_id, is_primary) "
                    "VALUES (:pid, :tid, :prim)"
                ),
                {"pid": pid, "tid": sid, "prim": (idx == 0)},
            )

    return {
        "updated_subtopics": updated_sub,
        "updated_classification": updated_cls,
        "not_found": not_found,
    }


def main():
    parser = argparse.ArgumentParser(description="Apply extracted topic tags to RDS.")
    parser.add_argument("--csv", default=str(DEFAULT_V2_CSV))
    parser.add_argument("--tree", default=str(DEFAULT_V2_TREE))
    parser.add_argument("--min-confidence", choices=["high", "medium", "low"], default="low")
    parser.add_argument(
        "--overwrite-classification",
        action="store_true",
        help="Also overwrite non-empty existing problems.classification.",
    )
    parser.add_argument(
        "--match-by",
        choices=["id", "question_ref"],
        default="id",
        help="Match DB problems by `id` (default) or `question_ref` (safe when DB IDs differ).",
    )
    parser.add_argument("--commit", action="store_true", help="Write changes to DB (default: dry-run).")
    args = parser.parse_args()

    csv_path = Path(args.csv)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    taxonomy = load_v2_taxonomy(Path(args.tree))
    eligible, skipped_low_conf, skipped_invalid = load_eligible_topic_rows(
        csv_path, args.min_confidence, taxonomy
    )
    print(
        f"Loaded {csv_path}: {len(eligible)} eligible rows (min_confidence={args.min_confidence}), "
        f"{skipped_low_conf} below confidence, {skipped_invalid} invalid/empty."
    )

    if not args.commit:
        print("DRY RUN: pass --commit to apply updates to RDS.")
        return

    import db_aws

    with db_aws.sql_db.connect() as conn:
        stats = apply_rows_to_db(
            conn,
            eligible,
            overwrite_classification=args.overwrite_classification,
            match_by=args.match_by,
        )
        conn.commit()
    print(f"Committed: {stats}")


if __name__ == "__main__":
    main()
