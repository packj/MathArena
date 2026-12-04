#!/usr/bin/env python3
"""
Standalone offline script to benchmark and extract answer text from answer images
using the Gemini Vision API. Does NOT modify the database.

Usage:
  .venv/bin/python extract_answers.py --mode benchmark --limit 50
  .venv/bin/python extract_answers.py --mode extract --limit 100
"""

import argparse
import base64
import csv
import json
import os
import time
from pathlib import Path

import boto3
import requests
import sqlalchemy
from botocore.exceptions import ClientError

import db_aws
from utils import check_answer_match, is_unambiguous_math_answer

S3_BUCKET = "math-arena-bucket"
DEFAULT_MODEL = "gemini-2.5-flash"

EXTRACTION_PROMPT = """You are reading an answer image from a middle-school math competition (MATHCOUNTS style).
The image may show just the final answer, or it may show a worked solution ending in a final answer.

Extract ONLY the final answer and return a JSON object with these exact keys:
- "answer": string containing the final answer, formatted cleanly for automated grading:
  - Use plain integers or decimals when applicable (e.g. "42", "-5", "3.25").
  - Use simplified fractions as "a/b" (e.g. "3/4", "-13/16").
  - Use "sqrt(x)" for square roots and "pi" for pi (e.g. "3*sqrt(2)", "9pi").
  - Omit trailing units like "cm", "sq in", "degrees", "students", etc., unless the answer is non-numeric.
  - If the image has multiple parts, is blank, cropped, or illegible, return "" and set confidence to "low".
- "confidence": one of "high", "medium", or "low".
- "notes": short note (e.g. "clean integer", "stripped unit cm", "worked solution", "multi-part").
"""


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


def fetch_s3_image(s3_client, answer_ref: str) -> bytes:
    """Fetch answer image bytes from S3."""
    key = answer_ref.replace("cards/", "").lstrip("/")
    try:
        resp = s3_client.get_object(Bucket=S3_BUCKET, Key=key)
        return resp["Body"].read()
    except ClientError as e:
        raise RuntimeError(f"S3 error for {key}: {e}") from e


def call_gemini_vision(api_key: str, model: str, image_bytes: bytes, mime_type: str, max_retries: int = 4):
    """Call Gemini REST API with an image and return (parsed_json, usage_metadata)."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": EXTRACTION_PROMPT},
                    {
                        "inline_data": {
                            "mime_type": mime_type,
                            "data": base64.b64encode(image_bytes).decode("ascii"),
                        }
                    },
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.0,
            "responseMimeType": "application/json",
        },
    }

    for attempt in range(max_retries):
        resp = requests.post(
            url,
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            json=payload,
            timeout=45,
        )
        if resp.status_code == 429 or resp.status_code >= 500:
            wait_sec = 2 ** (attempt + 1)
            time.sleep(wait_sec)
            continue
        if resp.status_code != 200:
            raise RuntimeError(f"Gemini API HTTP {resp.status_code}: {resp.text[:300]}")

        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            raise RuntimeError(f"No candidates in Gemini response: {data}")
        parts = (candidates[0].get("content") or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts).strip()
        parsed = json.loads(text)
        usage = data.get("usageMetadata") or {}
        return parsed, usage

    raise RuntimeError("Gemini API failed after retries (rate limit or server error).")


def run_benchmark(api_key: str, model: str, limit: int, out_dir: Path, delay: float):
    """Run extraction on problems that already have true_answer and measure accuracy."""
    db_aws.init_connection_pool()
    s3_client = boto3.client("s3")

    with db_aws.sql_db.connect() as conn:
        rows = conn.execute(
            sqlalchemy.text(
                """
                SELECT id, year, format, level, question_number, answer_ref, true_answer, accepted_answers
                FROM problems
                WHERE answer_ref IS NOT NULL AND TRIM(answer_ref) != ''
                  AND true_answer IS NOT NULL AND TRIM(true_answer) != ''
                ORDER BY RAND()
                LIMIT :limit
                """
            ),
            {"limit": limit},
        ).fetchall()

    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    total_prompt_tokens = 0
    total_output_tokens = 0

    for idx, r in enumerate(rows, 1):
        pid, year, fmt, lvl, qnum, ans_ref, true_ans, accepted_ans = r
        try:
            img_bytes = fetch_s3_image(s3_client, ans_ref)
            mime = detect_mime_type(img_bytes, ans_ref)
            parsed, usage = call_gemini_vision(api_key, model, img_bytes, mime)
            extracted = str(parsed.get("answer", "") or "").strip()
            confidence = str(parsed.get("confidence", "low") or "low").lower()
            notes = str(parsed.get("notes", "") or "").strip()
            matched = bool(extracted) and check_answer_match(extracted, accepted_ans, true_ans)
            total_prompt_tokens += int(usage.get("promptTokenCount", 0))
            total_output_tokens += int(usage.get("candidatesTokenCount", 0))
            status = "MATCH" if matched else "MISMATCH"
        except Exception as e:
            extracted = ""
            confidence = "error"
            notes = str(e)
            matched = False
            status = "ERROR"

        print(f"[{idx}/{len(rows)}] id={pid} ({year} {fmt} Q{qnum}) | true={true_ans!r} | got={extracted!r} | {confidence} | {status}")
        results.append(
            {
                "problem_id": pid,
                "year": year,
                "format": fmt,
                "level": lvl,
                "question_number": qnum,
                "answer_ref": ans_ref,
                "true_answer": true_ans,
                "extracted_answer": extracted,
                "confidence": confidence,
                "matched": matched,
                "notes": notes,
            }
        )
        if delay > 0 and idx < len(rows):
            time.sleep(delay)

    csv_path = out_dir / "benchmark_results.csv"
    if results:
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
            writer.writeheader()
            writer.writerows(results)

    total = len(results)
    matches = sum(1 for x in results if x["matched"])
    high = [x for x in results if x["confidence"] == "high"]
    high_matches = sum(1 for x in high if x["matched"])

    print("\n=== Benchmark Summary ===")
    print(f"Total tested: {total}")
    print(f"Overall match: {matches}/{total} ({(100.0 * matches / total) if total else 0:.1f}%)")
    if high:
        print(f"High-confidence match: {high_matches}/{len(high)} ({100.0 * high_matches / len(high):.1f}%)")
    print(f"Tokens used: prompt={total_prompt_tokens}, output={total_output_tokens}")
    print(f"Saved CSV to: {csv_path}")


def write_review_html(records, out_dir: Path):
    """Generate a static HTML page showing answer images side-by-side with extracted text."""
    html_path = out_dir / "review.html"
    rows_html = []
    for rec in records:
        pid = rec["problem_id"]
        img_rel = f"images/{pid}.png"
        conf = rec["confidence"]
        conf_color = {"high": "#27ae60", "medium": "#d35400", "low": "#c0392b"}.get(conf, "#555")
        rows_html.append(
            f"<tr>"
            f"<td>{pid}<br><small>{rec['year']} {rec['format']} {rec['level']} Q{rec['question_number']}</small></td>"
            f"<td><img src='{img_rel}' style='max-width:340px; max-height:180px; border:1px solid #ccc;'></td>"
            f"<td><strong>{rec['extracted_answer']}</strong></td>"
            f"<td style='color:{conf_color}; font-weight:bold;'>{conf}</td>"
            f"<td>{'Yes' if rec['is_unambiguous'] else 'No'}</td>"
            f"<td>{rec['notes']}</td>"
            f"</tr>"
        )
    content = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Extracted Answers Review</title>"
        "<style>body{font-family:Arial,sans-serif;margin:20px;}table{border-collapse:collapse;width:100%;}"
        "th,td{border:1px solid #ccc;padding:8px;text-align:left;vertical-align:top;}th{background:#f2f2f2;}</style>"
        "</head><body><h1>Extracted Answers Review (Dry Run)</h1>"
        "<table><thead><tr><th>Problem</th><th>Answer Image</th><th>Extracted Answer</th>"
        "<th>Confidence</th><th>Unambiguous</th><th>Notes</th></tr></thead><tbody>"
        + "\n".join(rows_html)
        + "</tbody></table></body></html>"
    )
    html_path.write_text(content, encoding="utf-8")
    return html_path


def run_extract(api_key: str, model: str, limit: int, out_dir: Path, delay: float):
    """Dry-run extraction on problems missing true_answer; writes JSONL, CSV, and review.html."""
    db_aws.init_connection_pool()
    s3_client = boto3.client("s3")

    out_dir.mkdir(parents=True, exist_ok=True)
    img_dir = out_dir / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_dir / "extracted_answers.jsonl"

    done_ids = set()
    records = []
    if jsonl_path.exists():
        for line in jsonl_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                done_ids.add(rec["problem_id"])
                records.append(rec)

    sql = """
        SELECT id, year, format, level, question_number, answer_ref
        FROM problems
        WHERE answer_ref IS NOT NULL AND TRIM(answer_ref) != ''
          AND (true_answer IS NULL OR TRIM(true_answer) = '')
        ORDER BY id ASC
    """
    if limit and limit > 0:
        sql += " LIMIT :limit"

    with db_aws.sql_db.connect() as conn:
        params = {"limit": limit} if (limit and limit > 0) else {}
        rows = conn.execute(sqlalchemy.text(sql), params).fetchall()

    pending = [r for r in rows if r[0] not in done_ids]
    print(f"Found {len(rows)} missing-answer problems ({len(done_ids)} already in checkpoint, {len(pending)} to process).")

    total_prompt_tokens = 0
    total_output_tokens = 0

    with jsonl_path.open("a", encoding="utf-8") as jf:
        for idx, r in enumerate(pending, 1):
            pid, year, fmt, lvl, qnum, ans_ref = r
            try:
                img_bytes = fetch_s3_image(s3_client, ans_ref)
                (img_dir / f"{pid}.png").write_bytes(img_bytes)
                mime = detect_mime_type(img_bytes, ans_ref)
                parsed, usage = call_gemini_vision(api_key, model, img_bytes, mime)
                extracted = str(parsed.get("answer", "") or "").strip()
                confidence = str(parsed.get("confidence", "low") or "low").lower()
                notes = str(parsed.get("notes", "") or "").strip()
                total_prompt_tokens += int(usage.get("promptTokenCount", 0))
                total_output_tokens += int(usage.get("candidatesTokenCount", 0))
            except Exception as e:
                extracted = ""
                confidence = "error"
                notes = str(e)

            rec = {
                "problem_id": pid,
                "year": year,
                "format": fmt,
                "level": lvl,
                "question_number": qnum,
                "answer_ref": ans_ref,
                "extracted_answer": extracted,
                "confidence": confidence,
                "is_unambiguous": is_unambiguous_math_answer(extracted),
                "notes": notes,
            }
            jf.write(json.dumps(rec) + "\n")
            jf.flush()
            records.append(rec)
            print(f"[{idx}/{len(pending)}] id={pid} -> {extracted!r} ({confidence})")

            if delay > 0 and idx < len(pending):
                time.sleep(delay)

    csv_path = out_dir / "extracted_answers.csv"
    if records:
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
            writer.writeheader()
            writer.writerows(records)

    html_path = write_review_html(records, out_dir)
    print(f"\nDone. Tokens used this run: prompt={total_prompt_tokens}, output={total_output_tokens}")
    print(f"CSV: {csv_path}")
    print(f"Review HTML: {html_path}")


def main():
    parser = argparse.ArgumentParser(description="Offline answer image extractor (no DB writes).")
    parser.add_argument("--mode", choices=["benchmark", "extract"], default="benchmark")
    parser.add_argument("--limit", type=int, default=50, help="Max problems to process (0 = all in extract mode)")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Gemini model name (default: {DEFAULT_MODEL})")
    parser.add_argument("--out-dir", default="extraction_output", help="Directory for output files")
    parser.add_argument("--delay", type=float, default=0.2, help="Seconds to sleep between API calls")
    args = parser.parse_args()

    api_key = load_gemini_api_key()
    out_dir = Path(args.out_dir)

    if args.mode == "benchmark":
        run_benchmark(api_key, args.model, args.limit, out_dir, args.delay)
    else:
        run_extract(api_key, args.model, args.limit, out_dir, args.delay)


if __name__ == "__main__":
    main()
