#!/usr/bin/env python3
"""
Offline script to categorize extracted problem text into the 3-4 level math tree
defined in topic_tree_v2.json using Gemini (text-only). Does NOT modify the database.

Usage:
  .venv/bin/python3 categorize_problems_text.py --limit 100
"""

import argparse
import csv
import json
import os
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests

DEFAULT_MODEL = "gemini-2.5-flash"
DEFAULT_TREE_PATH = Path(__file__).resolve().parent / "topic_tree_v2.json"
DEFAULT_INPUT_CSV = Path(__file__).resolve().parent / "problem_text_output" / "problem_text.csv"
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "topic_categorization_v2_output"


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


def load_tree_v2(tree_path: Path = DEFAULT_TREE_PATH) -> Dict[str, Any]:
    data = json.loads(tree_path.read_text(encoding="utf-8"))
    leaves: Dict[str, Dict[str, Any]] = {}

    def _walk(node: Dict[str, Any], top_cls: str, path_names: List[str], depth: int) -> None:
        name = node.get("display_name") or node.get("name") or node["id"]
        cur_path = path_names + [name]
        children = node.get("children") or []
        if not children:
            leaves[node["id"]] = {
                "id": node["id"],
                "name": name,
                "description": node.get("description", ""),
                "classification": top_cls,
                "path": " > ".join(cur_path),
                "depth": depth,
            }
        else:
            for ch in children:
                _walk(ch, top_cls, cur_path, depth + 1)

    for top in data.get("topics", []):
        _walk(top, top["db_classification"], [], 1)

    return {"raw": data, "leaves": leaves}


def build_system_prompt(tree: Dict[str, Any]) -> str:
    lines = [
        "You are categorizing middle-school math competition problems (MATHCOUNTS style) into a 3-4 level math taxonomy.",
        "Given a problem statement (and optional figure description), choose the single best primary leaf ID from the taxonomy below.",
        "Optionally provide a secondary leaf ID ONLY if the problem genuinely requires two distinct topics equally; otherwise set secondary_leaf_id to \"\".",
        "",
        "ALLOWED LEAF TOPICS (use exact leaf IDs):",
    ]

    def _emit(node: Dict[str, Any], indent: int) -> None:
        children = node.get("children") or []
        label = node.get("display_name") or node.get("name") or node["id"]
        if not children:
            lines.append(f"{'  ' * indent}- \"{node['id']}\": {label} — {node.get('description', '')}")
        else:
            lines.append(f"{'  ' * indent}* {label}")
            for ch in children:
                _emit(ch, indent + 1)

    for top in tree["raw"]["topics"]:
        _emit(top, 0)

    lines.extend([
        "",
        "Rules:",
        "- \"leaf_id\" MUST be one of the exact quoted leaf IDs above (never a parent category).",
        "- If a problem asks \"how many ...\" (counting arrangements, paths, geometric figures on a grid), prefer Probability & Counting leaves unless it is purely divisor counting (Number Theory).",
        "- Return ONLY a JSON object with these exact keys:",
        '  - "leaf_id": string (exact leaf ID)',
        '  - "secondary_leaf_id": string (exact leaf ID or "")',
        '  - "confidence": "high" | "medium" | "low"',
        '  - "notes": brief 1-sentence reason',
    ])
    return "\n".join(lines)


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
        return json.loads(sanitized)


def call_gemini_text(
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    max_retries: int = 4,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"parts": [{"text": user_prompt}]}],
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
            raise RuntimeError(f"No candidates: {data}")
        parts = (candidates[0].get("content") or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts).strip()
        if not text:
            finish_reason = candidates[0].get("finishReason", "UNKNOWN")
            raise RuntimeError(f"Empty response (finishReason={finish_reason})")
        parsed = parse_gemini_json(text)
        usage = data.get("usageMetadata") or {}
        return parsed, usage

    raise RuntimeError("Gemini API failed after retries.")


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


def write_csv(records: Dict[int, Dict[str, Any]], csv_path: Path) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "problem_id",
        "existing_classification",
        "classification",
        "leaf_id",
        "leaf_path",
        "secondary_leaf_id",
        "confidence",
        "notes",
        "total_tokens",
    ]
    sorted_recs = sorted(records.values(), key=lambda r: int(r["problem_id"]))
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in sorted_recs:
            writer.writerow({k: r.get(k, "") for k in fieldnames})


def main() -> None:
    load_dotenv_into_environ()

    parser = argparse.ArgumentParser(description="Categorize extracted problem text into 3-4 level math tree.")
    parser.add_argument("--limit", type=int, default=100, help="Max problems to process (0 = all).")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--delay", type=float, default=0.05)
    parser.add_argument("--tree", default=str(DEFAULT_TREE_PATH))
    parser.add_argument("--input-csv", default=str(DEFAULT_INPUT_CSV))
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--skip-errors", action="store_true")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found in environment or .env")

    tree = load_tree_v2(Path(args.tree))
    leaves = tree["leaves"]
    system_prompt = build_system_prompt(tree)

    problems: List[Dict[str, str]] = []
    with Path(args.input_csv).open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("confidence") == "error" or not (row.get("problem_text") or "").strip():
                continue
            problems.append(row)

    if args.limit > 0:
        problems = problems[: args.limit]

    out_dir = Path(args.output_dir)
    ckpt_path = out_dir / "categorization_checkpoint.jsonl"
    csv_path = out_dir / "categorization.csv"

    records = load_checkpoint(ckpt_path)
    print(f"Loaded {len(leaves)} leaf topics. Target batch={len(problems)}, already checkpointed={len(records)}, model={args.model}")

    new_calls = 0
    total_tokens = 0
    t_start = time.time()

    for idx, row in enumerate(problems, start=1):
        pid = int(row["problem_id"])
        if pid in records and (args.skip_errors or records[pid].get("confidence") != "error"):
            total_tokens += int(records[pid].get("total_tokens") or 0)
            continue

        fig_part = ""
        if str(row.get("has_essential_figure", "")).lower() == "true" and row.get("figure_description"):
            fig_part = f"\nFigure description: {row['figure_description']}"

        user_prompt = (
            f"Existing broad category (hint only): {row.get('classification', '')}\n"
            f"Problem text: {row['problem_text']}"
            f"{fig_part}"
        )

        try:
            raw_pred, usage = call_gemini_text(api_key, args.model, system_prompt, user_prompt)
            leaf_id = str(raw_pred.get("leaf_id") or "").strip()
            sec_id = str(raw_pred.get("secondary_leaf_id") or "").strip()
            if leaf_id not in leaves:
                raise RuntimeError(f"Invalid leaf_id '{leaf_id}'")
            if sec_id and (sec_id not in leaves or sec_id == leaf_id):
                sec_id = ""

            conf = str(raw_pred.get("confidence") or "low").strip().lower()
            if conf not in ("high", "medium", "low"):
                conf = "low"
            notes = str(raw_pred.get("notes") or "").strip()
            t_tok = int(usage.get("totalTokenCount") or 0)

            rec = {
                "problem_id": pid,
                "existing_classification": row.get("classification", ""),
                "classification": leaves[leaf_id]["classification"],
                "leaf_id": leaf_id,
                "leaf_path": leaves[leaf_id]["path"],
                "secondary_leaf_id": sec_id,
                "confidence": conf,
                "notes": notes,
                "total_tokens": t_tok,
            }
            new_calls += 1
            total_tokens += t_tok
        except Exception as e:
            rec = {
                "problem_id": pid,
                "existing_classification": row.get("classification", ""),
                "classification": "",
                "leaf_id": "",
                "leaf_path": "",
                "secondary_leaf_id": "",
                "confidence": "error",
                "notes": str(e)[:200],
                "total_tokens": 0,
            }

        records[pid] = rec
        append_checkpoint(ckpt_path, rec)

        if idx % 25 == 0 or idx == len(problems):
            elapsed = time.time() - t_start
            print(f"Progress: {idx}/{len(problems)} | new_calls={new_calls} | tokens={total_tokens:,} | {elapsed:.1f}s")

        if args.delay > 0:
            time.sleep(args.delay)

    write_csv(records, csv_path)

    batch_recs = [records[int(r["problem_id"])] for r in problems if int(r["problem_id"]) in records]
    conf_counts = Counter(r.get("confidence", "error") for r in batch_recs)
    leaf_counts = Counter(r.get("leaf_id", "") for r in batch_recs if r.get("leaf_id"))
    print("\n=== Categorization Summary ===")
    print(f"Batch size: {len(batch_recs)} | New API calls: {new_calls} | Tokens: {total_tokens:,}")
    print(f"Confidence: {dict(conf_counts)}")
    print(f"Distinct leaves used: {len(leaf_counts)}/{len(leaves)}")
    print("Top 15 leaves in batch:")
    for lid, cnt in leaf_counts.most_common(15):
        print(f"  {cnt:3d}x  {leaves[lid]['path']}")
    print(f"CSV written to: {csv_path}")


if __name__ == "__main__":
    main()
