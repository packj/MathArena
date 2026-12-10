#!/usr/bin/env python3
"""
Standalone offline script to extract problem text and essential figure descriptions
from S3 problem images using the Gemini Vision API. Does NOT modify the database.

Saves:
  - problem_text_output/problem_text_checkpoint.jsonl (resumable checkpoint)
  - problem_text_output/problem_text.csv
  - problem_text_output/review_sample.html (visual review of figures & text)

Usage:
  .venv/bin/python extract_problem_text.py --limit 250
"""

import argparse
import base64
import csv
import html
import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import boto3
import requests
import sqlalchemy
from botocore.exceptions import ClientError

S3_BUCKET = "math-arena-bucket"
DEFAULT_MODEL = "gemini-2.5-flash"
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "problem_text_output"

EXTRACTION_PROMPT = """You are transcribing a middle-school math competition problem (MATHCOUNTS style) from its image.

Your task is to extract the exact problem text and, ONLY if the problem includes a figure/diagram that is essential to solving it, provide a precise description of that figure.

Rules:
1. "problem_text": Transcribe the complete problem statement accurately. Use standard LaTeX ($...$) for mathematical expressions, fractions (\\frac{a}{b}), exponents, square roots (\\sqrt{x}), and symbols. Preserve any answer choices or formatting needed to understand the question. Do NOT solve the problem.
2. "has_essential_figure": Set to true ONLY if the image contains a geometric diagram, graph, coordinate plane, number line, grid, table/chart, Venn diagram, or other visual figure that is required to understand or solve the problem. Set to false if there is no figure OR if any illustration is purely decorative (e.g., clipart, cartoon, mascot, border, trophy).
3. "figure_description":
   - If "has_essential_figure" is true: write a clear, precise, self-contained description of the figure so someone who cannot see the image can still solve the problem. Include all labeled vertices/points, side lengths, angle measures, right-angle/parallel/congruent markings, shaded regions, coordinate values, and spatial relationships.
   - If "has_essential_figure" is false: return "".
4. "confidence": one of "high", "medium", or "low". Use "low" if text or diagram labels are cropped, blurry, or ambiguous.
5. "notes": brief 1-sentence note (e.g., "text only", "decorative clipart ignored", "right triangle with labeled legs").

Return ONLY a JSON object with these exact keys:
- "problem_text": string
- "has_essential_figure": boolean
- "figure_description": string
- "confidence": "high" | "medium" | "low"
- "notes": string
"""


def load_dotenv_into_environ() -> None:
    """Load key=value pairs from local .env into os.environ if not already set."""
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


def detect_mime_type(image_bytes: bytes, key: str) -> str:
    if image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if image_bytes.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if key.lower().endswith((".jpg", ".jpeg")):
        return "image/jpeg"
    return "image/png"


def fetch_s3_image(s3_client, ref: str, default_prefix: str = "Questions/") -> bytes:
    """Fetch question image bytes from S3, adding `Questions/` prefix if missing."""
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
    raise RuntimeError(f"S3 error for {ref} (tried {candidates}): {last_err}")


def parse_gemini_json(text: str) -> Dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        def _fix_escape(m: re.Match) -> str:
            seq = m.group(0)
            if seq in ('\\"', "\\\\", "\\/", "\\b", "\\f", "\\n", "\\r", "\\t"):
                return seq
            if seq.startswith("\\u") and len(seq) == 6:
                return seq
            return "\\\\" + seq[1:]

        sanitized = re.sub(r"\\(?:u[0-9a-fA-F]{4}|.)", _fix_escape, cleaned, flags=re.DOTALL)
        return json.loads(sanitized, strict=False)


def call_gemini_vision(
    api_key: str,
    model: str,
    prompt: str,
    image_bytes: bytes,
    mime_type: str,
    max_retries: int = 4,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Call Gemini REST API with an image and return (parsed_json, usage_metadata)."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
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
            "responseSchema": {
                "type": "OBJECT",
                "properties": {
                    "problem_text": {"type": "STRING"},
                    "has_essential_figure": {"type": "BOOLEAN"},
                    "figure_description": {"type": "STRING"},
                    "confidence": {"type": "STRING", "enum": ["high", "medium", "low"]},
                    "notes": {"type": "STRING"},
                },
                "required": ["problem_text", "has_essential_figure", "figure_description", "confidence", "notes"],
            },
        },
    }

    for attempt in range(max_retries):
        resp = requests.post(
            url,
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            json=payload,
            timeout=60,
        )
        if resp.status_code == 429 or resp.status_code >= 500:
            time.sleep(2 ** (attempt + 1))
            continue
        if resp.status_code != 200:
            raise RuntimeError(f"Gemini API HTTP {resp.status_code}: {resp.text[:300]}")

        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            raise RuntimeError(f"No candidates in Gemini response: {data}")
        parts = (candidates[0].get("content") or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts).strip()
        if not text:
            finish_reason = candidates[0].get("finishReason", "UNKNOWN")
            if finish_reason == "RECITATION" and attempt < max_retries - 1:
                payload["generationConfig"]["temperature"] = 0.5
                payload["contents"][0]["parts"][0]["text"] = (
                    prompt + "\n\nTranscribe accurately and describe any figure in your own original words."
                )
                time.sleep(1)
                continue
            raise RuntimeError(f"Empty response (finishReason={finish_reason})")
        parsed = parse_gemini_json(text)
        usage = data.get("usageMetadata") or {}
        return parsed, usage

    raise RuntimeError("Gemini API failed after retries (rate limit or server error).")


def load_checkpoint(ckpt_path: Path) -> Dict[int, Dict[str, Any]]:
    records: Dict[int, Dict[str, Any]] = {}
    if not ckpt_path.exists():
        return records
    for line in ckpt_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
            records[int(rec["problem_id"])] = rec
        except Exception:
            continue
    return records


def append_checkpoint(ckpt_path: Path, record: Dict[str, Any]) -> None:
    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
    with ckpt_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def write_outputs(records: Dict[int, Dict[str, Any]], csv_path: Path, review_html_path: Path) -> None:
    sorted_recs = sorted(records.values(), key=lambda r: int(r["problem_id"]))
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "problem_id",
        "question_ref",
        "classification",
        "problem_text",
        "has_essential_figure",
        "figure_description",
        "confidence",
        "notes",
        "prompt_tokens",
        "candidates_tokens",
        "total_tokens",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in sorted_recs:
            writer.writerow({k: r.get(k, "") for k in fieldnames})

    # Build a compact HTML review file (up to 100 items, prioritizing essential figures & low confidence)
    prioritized = sorted(
        sorted_recs,
        key=lambda r: (
            0 if r.get("confidence") in ("low", "error") else 1,
            0 if r.get("has_essential_figure") else 1,
            int(r["problem_id"]),
        ),
    )
    rows_html = []
    for r in prioritized[:100]:
        fig_badge = "YES" if r.get("has_essential_figure") else "no"
        rows_html.append(
            "<tr>"
            f"<td>{r['problem_id']}</td>"
            f"<td>{html.escape(str(r.get('classification', '')))}</td>"
            f"<td>{html.escape(str(r.get('problem_text', '')))}</td>"
            f"<td><strong>{fig_badge}</strong></td>"
            f"<td>{html.escape(str(r.get('figure_description', '')))}</td>"
            f"<td>{html.escape(str(r.get('confidence', '')))}</td>"
            f"<td>{html.escape(str(r.get('notes', '')))}</td>"
            "</tr>"
        )

    review_html = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>Problem Text & Figure Extraction Review</title>"
        "<style>body{font-family:sans-serif;margin:24px;}table{border-collapse:collapse;width:100%;}"
        "th,td{border:1px solid #ddd;padding:8px;text-align:left;vertical-align:top;}th{background:#f4f4f4;}</style>"
        "</head><body>"
        f"<h1>Extracted Problem Text & Figures ({len(sorted_recs)} total, showing up to 100)</h1>"
        "<table><thead><tr>"
        "<th>ID</th><th>Class</th><th>Problem Text</th><th>Essential Fig?</th>"
        "<th>Figure Description</th><th>Confidence</th><th>Notes</th>"
        "</tr></thead><tbody>"
        + "\n".join(rows_html)
        + "</tbody></table></body></html>"
    )
    review_html_path.write_text(review_html, encoding="utf-8")


def main() -> None:
    load_dotenv_into_environ()

    parser = argparse.ArgumentParser(description="Extract problem text & essential figure descriptions via Gemini Vision.")
    parser.add_argument("--limit", type=int, default=250, help="Max problems to process (0 = all).")
    parser.add_argument("--problem-ids", default="", help="Optional comma-separated problem IDs to process.")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--delay", type=float, default=0.15, help="Delay between API calls (seconds).")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--skip-errors", action="store_true", help="Skip problems that already failed in the checkpoint.")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found in environment or .env file.")

    import db_aws
    db_aws.init_connection_pool()
    s3_client = boto3.client("s3")

    out_dir = Path(args.output_dir)
    ckpt_path = out_dir / "problem_text_checkpoint.jsonl"
    csv_path = out_dir / "problem_text.csv"
    review_path = out_dir / "review_sample.html"

    with db_aws.sql_db.connect() as conn:
        # Exclude problems already stored in problem_ai_metadata if that table exists
        has_meta_table = conn.execute(
            sqlalchemy.text("SHOW TABLES LIKE 'problem_ai_metadata'")
        ).fetchone()
        if has_meta_table:
            rows = conn.execute(
                sqlalchemy.text(
                    "SELECT p.id, p.question_ref, p.classification "
                    "FROM problems p "
                    "LEFT JOIN problem_ai_metadata m ON m.problem_id = p.id "
                    "WHERE p.question_ref IS NOT NULL AND p.question_ref != '' "
                    "AND m.problem_id IS NULL "
                    "ORDER BY p.id ASC"
                )
            ).fetchall()
        else:
            rows = conn.execute(
                sqlalchemy.text(
                    "SELECT id, question_ref, classification "
                    "FROM problems "
                    "WHERE question_ref IS NOT NULL AND question_ref != '' "
                    "ORDER BY id ASC"
                )
            ).fetchall()

    if args.problem_ids.strip():
        id_filter = {int(x.strip()) for x in args.problem_ids.split(",") if x.strip()}
        rows = [r for r in rows if int(r[0]) in id_filter]
    elif args.limit > 0:
        rows = rows[: args.limit]

    records = load_checkpoint(ckpt_path)
    print(f"Target batch={len(rows)}, already checkpointed={len(records)}, model={args.model}")

    new_calls = 0
    total_prompt_tokens = 0
    total_candidates_tokens = 0
    total_tokens = 0
    t_start = time.time()

    for idx, (pid, q_ref, cls_name) in enumerate(rows, start=1):
        pid = int(pid)
        if pid in records and (args.skip_errors or records[pid].get("confidence") != "error"):
            r = records[pid]
            total_prompt_tokens += int(r.get("prompt_tokens") or 0)
            total_candidates_tokens += int(r.get("candidates_tokens") or 0)
            total_tokens += int(r.get("total_tokens") or 0)
            continue

        try:
            img_bytes = fetch_s3_image(s3_client, q_ref)
            mime = detect_mime_type(img_bytes, q_ref)
            raw_pred, usage = call_gemini_vision(api_key, args.model, EXTRACTION_PROMPT, img_bytes, mime)

            problem_text = str(raw_pred.get("problem_text") or "").strip()
            has_fig = bool(raw_pred.get("has_essential_figure", False))
            fig_desc = str(raw_pred.get("figure_description") or "").strip() if has_fig else ""
            conf = str(raw_pred.get("confidence") or "low").strip().lower()
            if conf not in ("high", "medium", "low"):
                conf = "low"
            if not problem_text:
                conf = "low"
            notes = str(raw_pred.get("notes") or "").strip()

            p_tok = int(usage.get("promptTokenCount") or 0)
            c_tok = int(usage.get("candidatesTokenCount") or 0)
            t_tok = int(usage.get("totalTokenCount") or (p_tok + c_tok))

            rec = {
                "problem_id": pid,
                "question_ref": q_ref,
                "classification": cls_name or "",
                "problem_text": problem_text,
                "has_essential_figure": has_fig,
                "figure_description": fig_desc,
                "confidence": conf,
                "notes": notes,
                "prompt_tokens": p_tok,
                "candidates_tokens": c_tok,
                "total_tokens": t_tok,
            }
            new_calls += 1
            total_prompt_tokens += p_tok
            total_candidates_tokens += c_tok
            total_tokens += t_tok
        except Exception as e:
            rec = {
                "problem_id": pid,
                "question_ref": q_ref,
                "classification": cls_name or "",
                "problem_text": "",
                "has_essential_figure": False,
                "figure_description": "",
                "confidence": "error",
                "notes": str(e)[:200],
                "prompt_tokens": 0,
                "candidates_tokens": 0,
                "total_tokens": 0,
            }

        records[pid] = rec
        append_checkpoint(ckpt_path, rec)

        if idx % 25 == 0 or idx == len(rows):
            elapsed = time.time() - t_start
            print(
                f"Progress: {idx}/{len(rows)} | new_calls={new_calls} | "
                f"tokens={total_tokens:,} (in={total_prompt_tokens:,}, out={total_candidates_tokens:,}) | "
                f"{elapsed:.1f}s"
            )

        if args.delay > 0:
            time.sleep(args.delay)

    write_outputs(records, csv_path, review_path)

    # Summary stats
    batch_recs = [records[int(r[0])] for r in rows if int(r[0]) in records]
    conf_counts = {"high": 0, "medium": 0, "low": 0, "error": 0}
    fig_count = 0
    for r in batch_recs:
        c = r.get("confidence", "error")
        conf_counts[c] = conf_counts.get(c, 0) + 1
        if r.get("has_essential_figure"):
            fig_count += 1

    print("\n=== Extraction Summary ===")
    print(f"Batch size: {len(batch_recs)} | New API calls: {new_calls}")
    print(f"Confidence: high={conf_counts['high']}, medium={conf_counts['medium']}, low={conf_counts['low']}, error={conf_counts['error']}")
    print(f"Essential figures detected: {fig_count}/{len(batch_recs)}")
    print(f"Tokens (batch total): prompt={total_prompt_tokens:,}, output={total_candidates_tokens:,}, total={total_tokens:,}")
    print(f"CSV written to: {csv_path}")
    print(f"HTML review written to: {review_path}")


if __name__ == "__main__":
    main()
