#!/usr/bin/env python3
"""
Phase 3: Validate a reviewed staging manifest, crop problem & answer PNGs,
upload to S3 (math-arena-bucket), and insert rows into the `problems` table.

Defaults to --dry-run (no S3 or DB writes). Pass --commit to execute.

Usage:
  .venv/bin/python publish_test.py staging/2025_state_sprint
  .venv/bin/python publish_test.py staging/2025_state_sprint --commit
"""

from __future__ import annotations

import argparse
import json
import os
from io import BytesIO
from pathlib import Path

import boto3
import sqlalchemy
from PIL import Image

import db_aws

S3_BUCKET = "math-arena-bucket"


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


def build_refs(year: str, level: str, fmt: str, qnum: int) -> dict:
    """Build S3 keys and DB ref strings matching existing MathArena conventions."""
    q_filename = f"{fmt}_{year}_{level}_Question{qnum:04d}.png"
    a_filename = f"Answer_{year}_{level}_{fmt}_{qnum}.png"
    return {
        "q_s3_key": f"Questions/{q_filename}",
        "question_ref": f"cards/{q_filename}",
        "a_s3_key": f"Answers/{a_filename}",
        "answer_ref": f"Answers/{a_filename}",
    }


def collect_items(manifest: dict, stage_dir: Path) -> tuple[dict, dict, list[str]]:
    """Collect problem and answer items keyed by question_number, plus warnings."""
    problems: dict[int, dict] = {}
    answers: dict[int, dict] = {}
    warnings: list[str] = []

    for page in manifest["pages"]:
        items = page.get("items", [])
        if items and not page.get("approved", False):
            warnings.append(f"Page {page['kind']} p{page['page_number']} is not marked approved.")

        img_path = stage_dir / page["image_file"]
        for it in items:
            qnum = int(it["question_number"])
            entry = {
                "question_number": qnum,
                "box_px": it["box_px"],
                "image_path": img_path,
                "true_answer": it.get("true_answer", "").strip(),
            }
            target = problems if page["kind"] == "problem" else answers
            if qnum in target:
                warnings.append(f"Duplicate {page['kind']} for question_number={qnum}")
                if page["kind"] == "problem":
                    existing = target[qnum]
                    existing.setdefault("parts", [(existing["image_path"], existing["box_px"])])
                    existing["parts"].append((img_path, it["box_px"]))
                    if entry["true_answer"] and not existing["true_answer"]:
                        existing["true_answer"] = entry["true_answer"]
                    continue
            entry["parts"] = [(img_path, it["box_px"])]
            target[qnum] = entry

    return problems, answers, warnings


def crop_png_bytes(image_path: Path, box_px: list[int]) -> bytes:
    with Image.open(image_path) as im:
        cropped = im.crop(tuple(box_px))
        buf = BytesIO()
        cropped.save(buf, format="PNG")
        return buf.getvalue()


def stitch_crops_horizontal(parts: list[tuple[Path, list[int]]], gap_px: int = 24) -> bytes:
    """Stitch multiple (image_path, box_px) crops left-to-right, bottom-aligned, on a white canvas."""
    crops = []
    for img_path, box_px in parts:
        with Image.open(img_path) as im:
            crops.append(im.crop(tuple(box_px)).convert("RGB"))
    if not crops:
        raise ValueError("No crops provided to stitch_crops_horizontal.")
    total_w = sum(c.width for c in crops) + gap_px * (len(crops) - 1)
    max_h = max(c.height for c in crops)
    canvas = Image.new("RGB", (total_w, max_h), (255, 255, 255))
    x = 0
    for c in crops:
        canvas.paste(c, (x, max_h - c.height))
        x += c.width + gap_px
    buf = BytesIO()
    canvas.save(buf, format="PNG")
    return buf.getvalue()


def render_item_png_bytes(entry: dict) -> bytes:
    """Render a single or multi-page problem/answer entry to PNG bytes."""
    parts = entry.get("parts") or [(entry["image_path"], entry["box_px"])]
    if len(parts) > 1:
        return stitch_crops_horizontal(parts)
    return crop_png_bytes(parts[0][0], parts[0][1])


def main() -> None:
    parser = argparse.ArgumentParser(description="Crop, upload to S3, and insert into DB.")
    parser.add_argument("stage_dir", help="Path to staging directory (e.g. staging/2025_state_sprint)")
    parser.add_argument("--commit", action="store_true", help="Actually upload to S3 and insert into DB")
    parser.add_argument("--overwrite", action="store_true", help="Allow overwriting existing DB/S3 entries")
    parser.add_argument("--allow-partial", action="store_true", help="Allow problems without matching answers")
    args = parser.parse_args()

    load_env_file()
    stage_dir = Path(args.stage_dir).resolve()
    manifest_path = stage_dir / "manifest.json"
    if not manifest_path.exists():
        raise SystemExit(f"manifest.json not found in {stage_dir}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    year = str(manifest["year"])
    level = manifest["level"]
    fmt = manifest["format"]

    problems, answers, warnings = collect_items(manifest, stage_dir)

    prob_nums = set(problems.keys())
    ans_nums = set(answers.keys())
    missing_ans = sorted(prob_nums - ans_nums)
    missing_prob = sorted(ans_nums - prob_nums)

    if missing_ans:
        warnings.append(f"Problems missing answers: {missing_ans}")
    if missing_prob:
        warnings.append(f"Answers without problems: {missing_prob}")

    # Check existing DB rows
    engine = db_aws.init_connection_pool()
    with engine.connect() as conn:
        existing_rows = conn.execute(
            sqlalchemy.text("""
                SELECT id, question_number
                FROM problems
                WHERE CAST(year AS CHAR) = :year
                  AND LOWER(TRIM(level)) = :level
                  AND LOWER(TRIM(format)) = :fmt
            """),
            {"year": year, "level": level, "fmt": fmt},
        ).fetchall()
    existing_by_q = {int(r._mapping["question_number"]): int(r._mapping["id"]) for r in existing_rows}

    all_qnums = sorted(prob_nums | ans_nums if args.allow_partial else prob_nums & ans_nums)
    duplicates_in_db = [q for q in all_qnums if q in existing_by_q]

    print("\n" + "=" * 72)
    print(f"PUBLISH PREVIEW: {year} {level} {fmt} ({'COMMIT' if args.commit else 'DRY-RUN'})")
    print("=" * 72)
    print(f"Problems staged: {len(problems)} | Answers staged: {len(answers)} | Paired: {len(all_qnums)}")
    print(f"Existing in DB for ({year}, {level}, {fmt}): {len(existing_by_q)}")

    for w in warnings:
        print(f"  [WARN] {w}")

    if duplicates_in_db and not args.overwrite:
        print(f"  [WARN] Already in DB (will skip unless --overwrite): {duplicates_in_db}")

    print("\nSample records:")
    for q in all_qnums[:5]:
        refs = build_refs(year, level, fmt, q)
        ta = answers[q]["true_answer"] if q in answers else ""
        print(f"  Q{q}: {refs['q_s3_key']} | {refs['a_s3_key']} | true_answer={ta!r}")
    if len(all_qnums) > 5:
        print(f"  ... and {len(all_qnums) - 5} more")

    if not args.commit:
        print("\nDry-run complete. Re-run with --commit to upload to S3 and insert into MySQL.")
        return

    if (missing_ans or missing_prob) and not args.allow_partial:
        raise SystemExit("Aborting: mismatched problem/answer numbers. Fix in review_boxes.py or pass --allow-partial.")

    s3_client = boto3.client("s3")
    inserted = 0
    updated = 0
    skipped = 0

    with engine.begin() as conn:
        for q in all_qnums:
            if q in existing_by_q and not args.overwrite:
                skipped += 1
                continue

            refs = build_refs(year, level, fmt, q)
            q_ref = None
            a_ref = None
            true_ans = None

            if q in problems:
                q_bytes = crop_png_bytes(problems[q]["image_path"], problems[q]["box_px"])
                s3_client.put_object(Bucket=S3_BUCKET, Key=refs["q_s3_key"], Body=q_bytes, ContentType="image/png")
                q_ref = refs["question_ref"]

            if q in answers:
                a_bytes = crop_png_bytes(answers[q]["image_path"], answers[q]["box_px"])
                s3_client.put_object(Bucket=S3_BUCKET, Key=refs["a_s3_key"], Body=a_bytes, ContentType="image/png")
                a_ref = refs["answer_ref"]
                true_ans = answers[q]["true_answer"] or None

            if q in existing_by_q:
                conn.execute(
                    sqlalchemy.text("""
                        UPDATE problems
                        SET question_ref = COALESCE(:q_ref, question_ref),
                            answer_ref = COALESCE(:a_ref, answer_ref),
                            true_answer = COALESCE(:true_ans, true_answer)
                        WHERE id = :id
                    """),
                    {"q_ref": q_ref, "a_ref": a_ref, "true_ans": true_ans, "id": existing_by_q[q]},
                )
                updated += 1
            else:
                conn.execute(
                    sqlalchemy.text("""
                        INSERT INTO problems
                            (year, level, format, question_number, question_ref, answer_ref, true_answer)
                        VALUES
                            (:year, :level, :fmt, :qnum, :q_ref, :a_ref, :true_ans)
                    """),
                    {
                        "year": year,
                        "level": level,
                        "fmt": fmt,
                        "qnum": q,
                        "q_ref": q_ref,
                        "a_ref": a_ref,
                        "true_ans": true_ans,
                    },
                )
                inserted += 1

    print(f"\nDone! Inserted={inserted}, Updated={updated}, Skipped={skipped}")


if __name__ == "__main__":
    main()
