#!/usr/bin/env python3
"""
Offline script to generate a hint and step-by-step solution for each problem
in problem_text_output/problem_text.csv using Gemini Flash (text-only) with
GEMINI_API_KEY. Does NOT modify the database.

Usage:
  .venv/bin/python3 generate_hints_solutions.py --limit 20
  .venv/bin/python3 generate_hints_solutions.py --problem-ids 1,2,3,4
  .venv/bin/python3 generate_hints_solutions.py --limit 100 --with-db-answers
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
DEFAULT_INPUT_CSV = Path(__file__).resolve().parent / "problem_text_output" / "problem_text.csv"
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "hints_solutions_output"

SYSTEM_PROMPT = """You are an expert middle-school math competition coach (MATHCOUNTS / AMC 8 style).
Given a math problem statement (plus an optional figure description, and optionally the verified true answer when available), generate:
1. "hint": A concise, encouraging 1-2 sentence hint that nudges the student toward the key insight or first step WITHOUT revealing the final answer or doing the full calculation.
2. "solution": A clear, student-friendly step-by-step solution using $...$ for inline math and $$...$$ for display math, ending with the final answer clearly stated.
3. "final_answer": Just the final answer value/expression (concise, e.g. "42", "\\frac{3}{4}", "12\\pi").
4. "confidence": "high" | "medium" | "low" (use "low" or "medium" if the problem text or figure description seems incomplete or ambiguous, or if your answer disagrees with a provided true_answer).
5. "notes": Brief 1-sentence note on any ambiguity, figure reliance, or verification check.

Return ONLY a valid JSON object with those exact 5 keys:
"hint", "solution", "final_answer", "confidence", "notes"."""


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


def parse_gemini_json(text: str) -> Dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    # Escape single-backslash LaTeX commands (\times, \frac, \binom, \right, \sqrt, etc.)
    # before json.loads so \t/\f/\b/\r aren't silently turned into control characters.
    def _fix_escape(m: re.Match) -> str:
        seq = m.group(0)
        if seq in ('\\"', "\\\\", "\\/", "\\n"):
            return seq
        if seq.startswith("\\u") and len(seq) == 6:
            return seq
        return "\\\\" + seq[1:]

    sanitized = re.sub(r"\\(?:u[0-9a-fA-F]{4}|.)", _fix_escape, cleaned, flags=re.DOTALL)
    return json.loads(sanitized, strict=False)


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
            "temperature": 0.2,
            "responseMimeType": "application/json",
            "responseSchema": {
                "type": "OBJECT",
                "properties": {
                    "hint": {"type": "STRING"},
                    "solution": {"type": "STRING"},
                    "final_answer": {"type": "STRING"},
                    "confidence": {"type": "STRING", "enum": ["high", "medium", "low"]},
                    "notes": {"type": "STRING"},
                },
                "required": ["hint", "solution", "final_answer", "confidence", "notes"],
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
            raise RuntimeError(f"No candidates: {data}")
        parts = (candidates[0].get("content") or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts).strip()
        if not text:
            finish_reason = candidates[0].get("finishReason", "UNKNOWN")
            if finish_reason == "RECITATION" and attempt < max_retries - 1:
                payload["generationConfig"]["temperature"] = 0.7
                payload["contents"][0]["parts"][0]["text"] = (
                    user_prompt + "\n\nPlease write the hint and solution completely in your own original words."
                )
                time.sleep(1)
                continue
            raise RuntimeError(f"Empty response (finishReason={finish_reason})")
        parsed = parse_gemini_json(text)
        usage = data.get("usageMetadata") or {}
        return parsed, usage

    raise RuntimeError("Gemini API failed after retries.")


def fetch_db_answers(problem_ids: List[int]) -> Dict[int, str]:
    """Optionally fetch true_answer from RDS `problems` table for grounding."""
    if not problem_ids:
        return {}
    import sqlalchemy
    from db_aws import sql_db

    out: Dict[int, str] = {}
    with sql_db.connect() as conn:
        rows = conn.execute(
            sqlalchemy.text("SELECT id, true_answer FROM problems WHERE id IN :ids").bindparams(
                sqlalchemy.bindparam("ids", expanding=True)
            ),
            {"ids": problem_ids},
        ).fetchall()
        for pid, ans in rows:
            if ans is not None and str(ans).strip():
                out[int(pid)] = str(ans).strip()
    return out


def _latex_to_plain(s: str) -> str:
    s = (s or "").strip()
    s = s.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    s = s.replace("\\left(", "(").replace("\\right)", ")")
    s = s.replace("\\$", "")
    s = re.sub(r"\^\{\s*\\circ\s*\}|\^\\circ|\\circ|°", "", s)
    # Convert \sqrt[n]{a} -> ^(n)sqrt(a) and \root{a} -> sqrt(a)
    s = re.sub(r"\\sqrt\[([^{}]+)\]\{([^{}]+)\}", r"^(\1)sqrt(\2)", s)
    s = re.sub(r"\\root\{([^{}]+)\}", r"sqrt(\1)", s)
    # Convert \sqrt{a} -> sqrt(a) iteratively
    for _ in range(3):
        s = re.sub(r"\\sqrt\{([^{}]+)\}", r"sqrt(\1)", s)
    # Convert mixed number a\frac{b}{c} -> a b/c before general \frac
    s = re.sub(r"(\d+)\s*\\frac\{(\d+)\}\{(\d+)\}", r"\1 \2/\3", s)
    # Convert \frac{a}{b} -> (a)/(b) iteratively for simple/nested braces
    for _ in range(3):
        s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s)
    # Drop braces around single tokens like 5^{12} -> 5^12
    s = re.sub(r"\{([^{}+\-*/\s]+)\}", r"\1", s)
    # Drop redundant parens around single-token numerators/denominators like (3), (2x), (sqrt(2))
    s = re.sub(r"\(([^()+\-*/]+(?:\([^()]+\))?)\)", r"\1", s)
    s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    s = s.replace("$", "").replace(",", "").replace("%", "").strip()
    return s


def _to_fraction(s: str):
    from fractions import Fraction
    s = s.strip()
    # Mixed number: "6 3/4" or "-6 3/4"
    m = re.fullmatch(r"(-?\d+)\s+(\d+)/(\d+)", s)
    if m:
        whole, num, den = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if den != 0:
            sign = -1 if whole < 0 else 1
            return Fraction(whole) + sign * Fraction(num, den)
    # Plain fraction or decimal/int
    try:
        return Fraction(s)
    except Exception:
        return None


def _strip_time_ampm(s: str) -> str:
    m = re.fullmatch(r"(\d{1,2}:\d{2})(?:\s*(?:a\.?m\.?|p\.?m\.?))?", s.strip(), flags=re.IGNORECASE)
    return m.group(1) if m else s


def _answers_match(final_answer: str, true_answer: str) -> bool:
    if not true_answer:
        return False
    fa = _latex_to_plain(final_answer)
    ta = _latex_to_plain(true_answer)
    if fa.lower() == ta.lower():
        return True
    if re.sub(r"[\s*]+", "", fa).lower() == re.sub(r"[\s*]+", "", ta).lower():
        return True
    # Fraction / mixed-number / decimal equivalence (e.g. 6 3/4 == 27/4, 171.50 == 171.5)
    f_fa = _to_fraction(fa)
    f_ta = _to_fraction(ta)
    if f_fa is not None and f_ta is not None and f_fa == f_ta:
        return True
    # Time HH:MM with optional am/pm
    if _strip_time_ampm(fa).lower() == _strip_time_ampm(ta).lower():
        return True
    # Base subscript like 33033_5 vs 33033, or ordinal/label noise like B(15, 4) vs (15, 4), (scenario) C vs C
    fa_clean = re.sub(r"^(?:\([^)]+\)\s*|[A-Z](?=\())", "", fa).strip()
    ta_clean = re.sub(r"^(?:\([^)]+\)\s*|[A-Z](?=\())", "", ta).strip()
    fa_clean = re.sub(r"(?:\^th\s*grade|_\d+)$", "", fa_clean, flags=re.IGNORECASE).strip()
    ta_clean = re.sub(r"(?:\^th\s*grade|_\d+)$", "", ta_clean, flags=re.IGNORECASE).strip()
    if fa_clean and fa_clean.lower() == ta_clean.lower():
        return True
    try:
        from utils import check_answer_match
        if check_answer_match(fa, None, ta):
            return True
    except Exception:
        pass
    return False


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
        "classification",
        "has_essential_figure",
        "true_answer",
        "final_answer",
        "answer_matches",
        "hint",
        "solution",
        "confidence",
        "notes",
        "prompt_tokens",
        "candidates_tokens",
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

    parser = argparse.ArgumentParser(description="Generate hints and solutions from problem text using Gemini Flash.")
    parser.add_argument("--limit", type=int, default=20, help="Max problems to process (0 = all).")
    parser.add_argument("--problem-ids", default="", help="Optional comma-separated problem IDs to process.")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--delay", type=float, default=0.05)
    parser.add_argument("--input-csv", default=str(DEFAULT_INPUT_CSV))
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--with-db-answers", action="store_true", help="Fetch true_answer from RDS for grounding/verification.")
    parser.add_argument("--skip-errors", action="store_true", help="Skip problems that previously errored.")
    parser.add_argument("--recheck", action="store_true", help="Re-evaluate answer_matches on checkpointed records without calling Gemini.")
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    ckpt_path = out_dir / "hints_solutions_checkpoint.jsonl"
    csv_path = out_dir / "hints_solutions.csv"
    records = load_checkpoint(ckpt_path)

    if args.recheck:
        for pid, rec in records.items():
            ta = rec.get("true_answer", "")
            fa = rec.get("final_answer", "")
            if ta and fa:
                rec["answer_matches"] = "yes" if _answers_match(fa, ta) else "no"
        write_csv(records, csv_path)
        match_counts = Counter(r.get("answer_matches", "unknown") for r in records.values())
        print(f"Rechecked {len(records)} checkpointed records. Answer matches: {dict(match_counts)}")
        return

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found in environment or .env")

    id_filter: Optional[set] = None
    if args.problem_ids.strip():
        id_filter = {int(x.strip()) for x in args.problem_ids.split(",") if x.strip()}

    problems: List[Dict[str, str]] = []
    with Path(args.input_csv).open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("confidence") == "error" or not (row.get("problem_text") or "").strip():
                continue
            pid = int(row["problem_id"])
            if id_filter is not None and pid not in id_filter:
                continue
            problems.append(row)

    if id_filter is None and args.limit > 0:
        problems = problems[: args.limit]

    db_answers: Dict[int, str] = {}
    if args.with_db_answers and problems:
        db_answers = fetch_db_answers([int(r["problem_id"]) for r in problems])
        print(f"Fetched {len(db_answers)} true_answer values from DB.")

    print(f"Target batch={len(problems)}, already checkpointed={len(records)}, model={args.model}")

    new_calls = 0
    total_tokens = 0
    t_start = time.time()

    for idx, row in enumerate(problems, start=1):
        pid = int(row["problem_id"])
        if pid in records and (args.skip_errors or records[pid].get("confidence") != "error"):
            total_tokens += int(records[pid].get("total_tokens") or 0)
            continue

        has_fig = str(row.get("has_essential_figure", "")).lower() == "true"
        fig_part = ""
        if has_fig and row.get("figure_description"):
            fig_part = f"\nFigure description: {row['figure_description']}"

        true_ans = db_answers.get(pid, "")
        ans_part = f"\nVerified true answer (for grounding/checking): {true_ans}" if true_ans else ""

        user_prompt = (
            f"Topic classification: {row.get('classification', '')}\n"
            f"Problem text: {row['problem_text']}"
            f"{fig_part}"
            f"{ans_part}"
        )

        try:
            raw_pred, usage = call_gemini_text(api_key, args.model, SYSTEM_PROMPT, user_prompt)
            hint = str(raw_pred.get("hint") or "").strip()
            solution = str(raw_pred.get("solution") or "").strip()
            final_answer = str(raw_pred.get("final_answer") or "").strip()
            if not hint or not solution:
                raise RuntimeError("Missing hint or solution in Gemini response")

            conf = str(raw_pred.get("confidence") or "low").strip().lower()
            if conf not in ("high", "medium", "low"):
                conf = "low"
            notes = str(raw_pred.get("notes") or "").strip()

            if true_ans:
                answer_matches = "yes" if _answers_match(final_answer, true_ans) else "no"
            else:
                answer_matches = "unknown"

            p_tok = int(usage.get("promptTokenCount") or 0)
            c_tok = int(usage.get("candidatesTokenCount") or 0)
            t_tok = int(usage.get("totalTokenCount") or (p_tok + c_tok))

            rec = {
                "problem_id": pid,
                "classification": row.get("classification", ""),
                "has_essential_figure": has_fig,
                "true_answer": true_ans,
                "final_answer": final_answer,
                "answer_matches": answer_matches,
                "hint": hint,
                "solution": solution,
                "confidence": conf,
                "notes": notes,
                "prompt_tokens": p_tok,
                "candidates_tokens": c_tok,
                "total_tokens": t_tok,
            }
            new_calls += 1
            total_tokens += t_tok
        except Exception as e:
            rec = {
                "problem_id": pid,
                "classification": row.get("classification", ""),
                "has_essential_figure": has_fig,
                "true_answer": true_ans,
                "final_answer": "",
                "answer_matches": "error",
                "hint": "",
                "solution": "",
                "confidence": "error",
                "notes": str(e)[:200],
                "prompt_tokens": 0,
                "candidates_tokens": 0,
                "total_tokens": 0,
            }

        records[pid] = rec
        append_checkpoint(ckpt_path, rec)

        if idx % 10 == 0 or idx == len(problems):
            elapsed = time.time() - t_start
            print(f"Progress: {idx}/{len(problems)} | new_calls={new_calls} | tokens={total_tokens:,} | {elapsed:.1f}s")

        if args.delay > 0:
            time.sleep(args.delay)

    write_csv(records, csv_path)

    batch_recs = [records[int(r["problem_id"])] for r in problems if int(r["problem_id"]) in records]
    conf_counts = Counter(r.get("confidence", "error") for r in batch_recs)
    match_counts = Counter(r.get("answer_matches", "unknown") for r in batch_recs)
    print("\n=== Hints & Solutions Summary ===")
    print(f"Batch size: {len(batch_recs)} | New API calls: {new_calls} | Tokens: {total_tokens:,}")
    print(f"Confidence: {dict(conf_counts)}")
    print(f"Answer matches: {dict(match_counts)}")
    print(f"CSV written to: {csv_path}")


if __name__ == "__main__":
    main()
