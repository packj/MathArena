#!/usr/bin/env python3
"""
Standalone offline script to benchmark and extract canonical math classifications
and Level-2 subtopics from S3 problem images using the Gemini Vision API.
Does NOT modify the database.

Usage:
  .venv/bin/python tag_problems_vision.py --mode benchmark --limit 50
  .venv/bin/python tag_problems_vision.py --mode extract --limit 100
"""

import argparse
import base64
import csv
import html
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import boto3
import requests
import sqlalchemy
from botocore.exceptions import ClientError

S3_BUCKET = "math-arena-bucket"
DEFAULT_MODEL = "gemini-2.5-flash"
DEFAULT_TREE_PATH = Path(__file__).resolve().parent / "topic_tree.json"
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "topic_tagging_output"


def load_topic_tree(tree_path: Path = DEFAULT_TREE_PATH) -> Dict[str, Any]:
    """Load and index topic_tree.json."""
    data = json.loads(tree_path.read_text(encoding="utf-8"))
    valid_classifications = []
    subtopic_to_parent = {}
    subtopic_names = {}
    for cat in data["topics"]:
        cls_name = cat["db_classification"]
        valid_classifications.append(cls_name)
        for child in cat["children"]:
            sid = child["id"]
            subtopic_to_parent[sid] = cls_name
            subtopic_names[sid] = child["name"]
    return {
        "raw": data,
        "valid_classifications": set(valid_classifications),
        "subtopic_to_parent": subtopic_to_parent,
        "subtopic_names": subtopic_names,
    }


def build_tagging_prompt(taxonomy: Dict[str, Any]) -> str:
    """Build a structured prompt constrained to topic_tree.json."""
    lines = [
        "You are classifying a middle-school math competition problem (MATHCOUNTS style) from its image.",
        "Choose the single best Level-1 classification and 1 to 2 Level-2 subtopic IDs from the taxonomy below.",
        "",
        "ALLOWED TAXONOMY (use exact classification names and subtopic IDs):",
    ]
    for cat in taxonomy["raw"]["topics"]:
        lines.append(f"- Classification: \"{cat['db_classification']}\"")
        for child in cat["children"]:
            lines.append(f"  - \"{child['id']}\": {child['name']} ({child['description']})")

    lines.extend([
        "",
        "Rules:",
        "- If a problem asks 'how many ...' (e.g. counting geometric figures on a grid, arrangements, or paths), classify it under \"Probability and Counting\" (not \"Geometry\").",
        "",
        "Return ONLY a JSON object with these exact keys:",
        '- "classification": exact Level-1 classification string from above.',
        '- "subtopics": array of 1 to 2 exact Level-2 subtopic IDs (primary subtopic first).',
        '- "confidence": one of "high", "medium", or "low".',
        '- "notes": brief 1-sentence reason.',
    ])
    return "\n".join(lines)


def validate_and_normalize_prediction(
    raw: Dict[str, Any], taxonomy: Dict[str, Any]
) -> Tuple[str, List[str], str, str]:
    """Validate and normalize LLM JSON output against topic_tree.json."""
    valid_cls = taxonomy["valid_classifications"]
    sub_to_parent = taxonomy["subtopic_to_parent"]

    cls_val = str(raw.get("classification") or "").strip()
    raw_subs = raw.get("subtopics") or []
    if isinstance(raw_subs, str):
        raw_subs = [s.strip() for s in raw_subs.split(",") if s.strip()]

    clean_subs: List[str] = []
    for s in raw_subs:
        sid = str(s).strip()
        if sid in sub_to_parent and sid not in clean_subs:
            clean_subs.append(sid)
        if len(clean_subs) >= 3:
            break

    if cls_val not in valid_cls:
        if clean_subs:
            cls_val = sub_to_parent[clean_subs[0]]
        else:
            cls_val = "None"

    conf = str(raw.get("confidence") or "low").strip().lower()
    if conf not in ("high", "medium", "low"):
        conf = "low"
    if not clean_subs or cls_val == "None":
        conf = "low"

    notes = str(raw.get("notes") or "").strip()
    return cls_val, clean_subs, conf, notes


def load_gemini_api_key() -> str:
    """Load GEMINI_API_KEY from environment or local .env file."""
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key.strip()
    env_path = Path(__file__).resolve().parent / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("GEMINI_API_KEY not found in environment or .env file.")


def detect_mime_type(image_bytes: bytes, key: str) -> str:
    if image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if image_bytes.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if key.lower().endswith((".jpg", ".jpeg")):
        return "image/jpeg"
    return "image/png"


def fetch_s3_image(s3_client, ref: str, default_prefix: str = "Questions/") -> bytes:
    """Fetch question/answer image bytes from S3, adding `Questions/` prefix if missing."""
    key = ref.replace("cards/", "").lstrip("/")
    candidates = [key]
    if not key.startswith(("Questions/", "Answers/")):
        candidates.insert(0, f"{default_prefix}{key}")

    last_err = None
    for cand in candidates:
        try:
            resp = s3_client.get_object(Bucket=S3_BUCKET, Key=cand)
            return resp["Body"].read()
        except ClientError as e:
            last_err = e
    raise RuntimeError(f"S3 error for {key}: {last_err}") from last_err


def call_gemini_vision(
    api_key: str,
    model: str,
    prompt: str,
    image_bytes: bytes,
    mime_type: str,
    max_retries: int = 3,
) -> Dict[str, Any]:
    """Call Gemini Vision API and parse JSON response."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    b64_img = base64.b64encode(image_bytes).decode("ascii")
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": mime_type, "data": b64_img}},
                ]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.1,
        },
    }

    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            resp = requests.post(url, json=payload, timeout=45)
            if resp.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 * attempt)
                last_err = RuntimeError(f"HTTP {resp.status_code}: {resp.text[:200]}")
                continue
            resp.raise_for_status()
            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)
        except Exception as e:
            last_err = e
            time.sleep(1.5 * attempt)

    raise RuntimeError(f"Gemini API failed after {max_retries} attempts: {last_err}")


def load_checkpoint(path: Path, retry_errors: bool = True) -> Dict[int, Dict[str, Any]]:
    records: Dict[int, Dict[str, Any]] = {}
    if not path.exists():
        return records
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if retry_errors and rec.get("confidence") == "error":
                continue
            records[int(rec["problem_id"])] = rec
    return records


def append_checkpoint(path: Path, record: Dict[str, Any]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def write_csv_and_review(
    records: Dict[int, Dict[str, Any]],
    csv_path: Path,
    review_html_path: Path,
    taxonomy: Dict[str, Any],
):
    """Write extracted topic tags CSV and HTML review page for low-confidence items."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    sorted_recs = [records[pid] for pid in sorted(records.keys())]

    fieldnames = [
        "problem_id",
        "question_ref",
        "existing_classification",
        "predicted_classification",
        "subtopics",
        "confidence",
        "notes",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in sorted_recs:
            writer.writerow({
                "problem_id": r["problem_id"],
                "question_ref": r.get("question_ref", ""),
                "existing_classification": r.get("existing_classification", ""),
                "predicted_classification": r.get("predicted_classification", ""),
                "subtopics": json.dumps(r.get("subtopics", [])),
                "confidence": r.get("confidence", "low"),
                "notes": r.get("notes", ""),
            })

    review_items = [
        r for r in sorted_recs if r.get("confidence") in ("low", "medium", "error")
    ]
    rows_html = []
    for r in review_items[:300]:
        subs_str = ", ".join(
            f"{sid} ({taxonomy['subtopic_names'].get(sid, '?')})"
            for sid in r.get("subtopics", [])
        )
        rows_html.append(
            "<tr>"
            f"<td>{r['problem_id']}</td>"
            f"<td>{html.escape(str(r.get('question_ref', '')))}</td>"
            f"<td>{html.escape(str(r.get('existing_classification', '')))}</td>"
            f"<td><strong>{html.escape(str(r.get('predicted_classification', '')))}</strong></td>"
            f"<td>{html.escape(subs_str)}</td>"
            f"<td>{html.escape(str(r.get('confidence', '')))}</td>"
            f"<td>{html.escape(str(r.get('notes', '')))}</td>"
            "</tr>"
        )

    review_html = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>Topic Tagging Review</title>"
        "<style>body{font-family:sans-serif;margin:24px;}table{border-collapse:collapse;width:100%;}"
        "th,td{border:1px solid #ddd;padding:8px;text-align:left;}th{background:#f4f4f4;}</style>"
        "</head><body>"
        f"<h1>Low/Medium Confidence Topic Tags ({len(review_items)} total, showing up to 300)</h1>"
        "<table><thead><tr>"
        "<th>ID</th><th>Question Ref</th><th>Existing Class</th>"
        "<th>Predicted Class</th><th>Subtopics</th><th>Confidence</th><th>Notes</th>"
        "</tr></thead><tbody>"
        + "\n".join(rows_html)
        + "</tbody></table></body></html>"
    )
    review_html_path.write_text(review_html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Tag MathArena problems using Gemini Vision + topic_tree.json.")
    parser.add_argument("--mode", choices=["benchmark", "extract"], required=True)
    parser.add_argument("--limit", type=int, default=0, help="Max problems to process (0 = all).")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--delay", type=float, default=0.25, help="Delay between API calls (seconds).")
    parser.add_argument("--include-already-tagged", action="store_true")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    args = parser.parse_args()

    taxonomy = load_topic_tree()
    prompt = build_tagging_prompt(taxonomy)
    api_key = load_gemini_api_key()
    s3_client = boto3.client("s3")

    out_dir = Path(args.output_dir)
    ckpt_path = out_dir / (
        "benchmark_checkpoint.jsonl" if args.mode == "benchmark" else "topic_tags_checkpoint.jsonl"
    )
    csv_path = out_dir / (
        "benchmark_topic_tags.csv" if args.mode == "benchmark" else "topic_tags.csv"
    )
    review_path = out_dir / "review_low_confidence.html"

    import db_aws

    with db_aws.sql_db.connect() as conn:
        if args.mode == "benchmark":
            rows = conn.execute(
                sqlalchemy.text(
                    "SELECT id, question_ref, classification, tags "
                    "FROM problems "
                    "WHERE question_ref IS NOT NULL AND question_ref != '' "
                    "AND classification IN ('Arithmetic', 'Algebra', 'Number Theory', 'Geometry', 'Statistics', 'Probability and Counting') "
                    "ORDER BY id ASC"
                )
            ).fetchall()
        else:
            where_extra = "" if args.include_already_tagged else "AND (subtopics IS NULL OR subtopics = '') "
            rows = conn.execute(
                sqlalchemy.text(
                    "SELECT id, question_ref, classification, tags "
                    "FROM problems "
                    f"WHERE question_ref IS NOT NULL AND question_ref != '' {where_extra}"
                    "ORDER BY id ASC"
                )
            ).fetchall()

    if args.limit > 0:
        rows = rows[: args.limit]

    records = load_checkpoint(ckpt_path)
    print(f"Mode={args.mode}, total candidates={len(rows)}, already checkpointed={len(records)}")

    for idx, (pid, q_ref, existing_cls, existing_tags) in enumerate(rows, start=1):
        pid = int(pid)
        if pid in records:
            continue
        try:
            img_bytes = fetch_s3_image(s3_client, q_ref)
            mime = detect_mime_type(img_bytes, q_ref)
            raw_pred = call_gemini_vision(api_key, args.model, prompt, img_bytes, mime)
            pred_cls, subtopics, conf, notes = validate_and_normalize_prediction(raw_pred, taxonomy)
            rec = {
                "problem_id": pid,
                "question_ref": q_ref,
                "existing_classification": existing_cls or "",
                "existing_tags": existing_tags or "",
                "predicted_classification": pred_cls,
                "subtopics": subtopics,
                "confidence": conf,
                "notes": notes,
            }
        except Exception as e:
            rec = {
                "problem_id": pid,
                "question_ref": q_ref,
                "existing_classification": existing_cls or "",
                "existing_tags": existing_tags or "",
                "predicted_classification": "None",
                "subtopics": [],
                "confidence": "error",
                "notes": str(e)[:200],
            }

        records[pid] = rec
        append_checkpoint(ckpt_path, rec)
        if idx % 10 == 0 or idx == len(rows):
            print(f"Processed {idx}/{len(rows)} (last id={pid}, cls={rec['predicted_classification']}, conf={rec['confidence']})")
        if args.delay > 0:
            time.sleep(args.delay)

    write_csv_and_review(records, csv_path, review_path, taxonomy)
    print(f"Wrote {csv_path} and {review_path}")

    if args.mode == "benchmark" and records:
        matched = sum(
            1 for r in records.values()
            if r.get("existing_classification") == r.get("predicted_classification")
        )
        print(f"Benchmark classification agreement: {matched}/{len(records)} ({100.0 * matched / len(records):.1f}%)")


if __name__ == "__main__":
    main()
