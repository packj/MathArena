#!/usr/bin/env python3
"""
Phase 1: Render MATHCOUNTS PDF pages and use Gemini Vision to detect
bounding boxes for problems and answers, staging results locally.

Usage:
  .venv/bin/python detect_boxes.py \
    --problem-pdf "/home/packj/doc/mathcounts/pdfs/tests/sprint/2025 State Sprint.pdf" \
    --answer-pdf "/home/packj/doc/mathcounts/pdfs/tests/answers/2025 State Answers.pdf" \
    --year 2025 --level state --format sprint
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import time
from pathlib import Path

import fitz  # PyMuPDF
import requests
from PIL import Image

DEFAULT_MODEL = "gemini-2.5-flash"
DEFAULT_DPI = 200
DEFAULT_STAGING_ROOT = Path(__file__).resolve().parent / "staging"

# Gemini 2.5 Flash pricing (per 1M tokens, USD) for rough cost reporting
PRICE_INPUT_PER_M = 0.30
PRICE_OUTPUT_PER_M = 2.50

PROBLEM_PROMPT = """You are detecting bounding boxes for math competition problems on a single PDF page.
Find every numbered problem on this page.

Return a JSON object with this exact schema:
{
  "page_type": "problems" | "other",
  "items": [
    {
      "question_number": <integer>,
      "box_2d": [<ymin>, <xmin>, <ymax>, <xmax>]
    }
  ]
}

Rules:
- Coordinates in "box_2d" MUST be integers normalized to 0..1000 ([ymin, xmin, ymax, xmax]).
- MATHCOUNTS layout: each problem has a problem number and answer blank (e.g. "1. _____________") on the LEFT, and the problem text and any diagram/figure to the RIGHT or BELOW.
- "xmin" MUST start at the left edge of the problem number and include the answer blank on the left (never start at the problem text column).
- Each box MUST enclose BOTH the full problem text AND any diagram/figure/table belonging to that problem (never box only the figure without the text, or only the text without the figure).
- Do NOT include page headers, footers, copyright lines, or neighboring problems.
- If the page is a cover page, instructions page, or "Forms of Answers" page with no numbered problems, return {"page_type": "other", "items": []}.
"""

ANSWER_PROMPT = """You are detecting bounding boxes and extracting answers from a MATHCOUNTS answer key or solutions page.
Your target round is ONLY: {format_upper} ROUND.

Find every numbered answer entry on this page that belongs to the {format_upper} round.

Return a JSON object with this exact schema:
{{
  "page_type": "answers" | "other",
  "items": [
    {{
      "question_number": <integer>,
      "box_2d": [<ymin>, <xmin>, <ymax>, <xmax>],
      "true_answer": "<string>"
    }}
  ]
}}

Rules:
- Coordinates in "box_2d" MUST be integers normalized to 0..1000 ([ymin, xmin, ymax, xmax]).
- ONLY box answers for the {format_upper} round. Ignore any Sprint, Target, Team, or Countdown entries that are NOT {format_upper}.
- If a page has multiple sections/columns (e.g., Sprint, Target, and Team on the same page), ONLY box the {format_upper} section.
- If the entire page belongs to a different round (not {format_upper}) or has no {format_upper} answers, return {{"page_type": "other", "items": []}}.
- Each box MUST enclose the problem number and its answer (e.g., "1. 42" or "1. ______ 42").
- Format "true_answer" cleanly for automated grading:
  - Plain integers or decimals when applicable (e.g. "42", "-5", "3.25", "19083" — strip thousands-separator commas from numbers, but keep commas in ordered pairs like "(8,19)").
  - For equivalent forms separated by "or" (e.g. "$12 or $12.00", "s^2*sqrt(2) or sqrt(2)*s^2"), return ONLY the first/simplest form ("12", "s^2*sqrt(2)") — never return both forms.
  - Simplified fractions as "a/b" (e.g. "3/4").
  - Radicals as "sqrt(x)" and pi as "pi" (e.g. "3*sqrt(2)", "9pi").
  - ALWAYS strip all units, currency symbols, and unit/label words (e.g., "$", "%", "°", "cm", "cm^2", "sq in", "degrees", "hours", "minutes", "seconds", "miles", "mph", "ways", "students") — return ONLY the pure numeric/math value unless the answer itself is non-numeric text (e.g. "Saturday").
- If the page has no numbered answers, return {{"page_type": "other", "items": []}}.
"""


def load_gemini_api_key() -> str:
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


def should_skip_text_page(text: str, kind: str, target_format: str) -> bool:
    """Quick pre-filter using embedded PDF text to avoid wasting tokens on cover/other-round pages."""
    stripped = text.strip()
    if not stripped:
        return False  # Could be scanned image; let Vision decide
    lower = stripped.lower()
    if "do not begin until you are instructed" in lower:
        return True
    if "founding sponsors" in lower and "answer key" not in lower:
        return True
    if "forms of answers" in lower and "1." not in lower:
        return True
    if kind == "answer" and "answer key" in lower:
        # In multi-round Answer Key PDFs, skip pages clearly labeled for a different round
        other_rounds = [r for r in ("sprint", "target", "team", "countdown") if r != target_format.lower()]
        if f"{target_format.lower()} round" not in lower:
            if any(f"{r} round" in lower for r in other_rounds):
                return True
    return False


def call_gemini_vision(api_key: str, model: str, image_bytes: bytes, prompt: str, response_schema: dict, max_retries: int = 4):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": "image/png",
                            "data": base64.b64encode(image_bytes).decode("ascii"),
                        }
                    },
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.0,
            "responseMimeType": "application/json",
            "responseSchema": response_schema,
        },
    }
    headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}

    for attempt in range(max_retries):
        resp = requests.post(url, headers=headers, json=payload, timeout=90)
        if resp.status_code in (429, 500, 502, 503, 504):
            wait = 2 ** (attempt + 1)
            print(f"  [retry {attempt+1}/{max_retries}] HTTP {resp.status_code}, waiting {wait}s...")
            time.sleep(wait)
            continue
        resp.raise_for_status()
        data = resp.json()
        usage = data.get("usageMetadata", {})
        candidates = data.get("candidates", [])
        if not candidates:
            raise RuntimeError(f"No candidates returned: {data}")
        text = candidates[0]["content"]["parts"][0]["text"]
        return json.loads(text), usage

    raise RuntimeError(f"Gemini API failed after {max_retries} retries.")


def build_schema(kind: str) -> dict:
    item_props = {
        "question_number": {"type": "INTEGER"},
        "box_2d": {"type": "ARRAY", "items": {"type": "INTEGER"}, "minItems": 4, "maxItems": 4},
    }
    required = ["question_number", "box_2d"]
    if kind == "answer":
        item_props["true_answer"] = {"type": "STRING"}
        required.append("true_answer")
    return {
        "type": "OBJECT",
        "properties": {
            "page_type": {"type": "STRING"},
            "items": {
                "type": "ARRAY",
                "items": {"type": "OBJECT", "properties": item_props, "required": required},
            },
        },
        "required": ["page_type", "items"],
    }


def box_1000_to_px(box_2d: list, width: int, height: int, pad_px: int = 8) -> list[int] | None:
    """Convert normalized [ymin, xmin, ymax, xmax] (0..1000) to pixel [x1, y1, x2, y2] with padding."""
    if len(box_2d) == 1 and isinstance(box_2d[0], list):
        box_2d = box_2d[0]
    if len(box_2d) != 4:
        return None
    ymin, xmin, ymax, xmax = box_2d
    x1 = max(0, int(round(xmin / 1000.0 * width)) - pad_px)
    y1 = max(0, int(round(ymin / 1000.0 * height)) - pad_px)
    x2 = min(width, int(round(xmax / 1000.0 * width)) + pad_px)
    y2 = min(height, int(round(ymax / 1000.0 * height)) + pad_px)
    if x2 <= x1 or y2 <= y1:
        return None
    return [x1, y1, x2, y2]


def refine_problem_boxes_with_fitz(
    page: fitz.Page, items: list[dict], dpi: int, w: int, h: int, pad_px: int
) -> list[dict]:
    """
    Use PyMuPDF embedded word coordinates as a deterministic safety net:
    1. Anchor xmin to the left edge of "<qnum>." so the problem number & answer blank
       on the left are never clipped.
    2. Union Gemini's box with all text words in that problem's vertical band so
       problem text is never excluded when a figure is present.
    Falls back cleanly (no-op) for scanned PDFs with no embedded text.
    """
    words = page.get_text("words")
    if not words or not items:
        return items

    scale = dpi / 72.0
    px_words = [
        (wx0 * scale, wy0 * scale, wx1 * scale, wy1 * scale, wtxt)
        for wx0, wy0, wx1, wy1, wtxt, *_ in words
        if (wy0 * scale) > h * 0.07 and (wy1 * scale) < h * 0.94
    ]
    if not px_words:
        return items

    # Locate the leftmost "<qnum>." anchor for each detected question_number
    anchors: dict[int, tuple[float, float, float, float]] = {}
    for it in items:
        qnum = it["question_number"]
        targets = {f"{qnum}.", f"{qnum})"}
        candidates = [pw for pw in px_words if pw[4].strip() in targets and pw[0] < w * 0.45]
        if not candidates:
            continue
        # Prefer leftmost, then closest vertically to Gemini's box
        gy_mid = (it["box_px"][1] + it["box_px"][3]) / 2.0
        best = min(candidates, key=lambda c: (round(c[0] / 20.0), abs(((c[1] + c[3]) / 2.0) - gy_mid)))
        anchors[qnum] = best[:4]

    if not anchors:
        return items

    # Sort anchored items top-to-bottom to determine vertical bands
    ordered_q = sorted(anchors.keys(), key=lambda q: anchors[q][1])
    bands: dict[int, tuple[float, float]] = {}
    for idx, q in enumerate(ordered_q):
        top_y = anchors[q][1] - 4
        bot_y = (anchors[ordered_q[idx + 1]][1] - 6) if idx + 1 < len(ordered_q) else h * 0.93
        bands[q] = (top_y, bot_y)

    for it in items:
        qnum = it["question_number"]
        if qnum not in bands:
            continue
        top_y, bot_y = bands[qnum]
        band_words = [pw for pw in px_words if top_y <= ((pw[1] + pw[3]) / 2.0) <= bot_y]
        if not band_words:
            continue

        tx1 = max(0, int(min(pw[0] for pw in band_words)) - pad_px)
        ty1 = max(0, int(min(pw[1] for pw in band_words)) - pad_px)
        tx2 = min(w, int(max(pw[2] for pw in band_words)) + pad_px)
        ty2 = min(h, int(max(pw[3] for pw in band_words)) + pad_px)

        gx1, gy1, gx2, gy2 = it["box_px"]
        it["box_px"] = [
            min(gx1, tx1),
            min(gy1, ty1),
            max(gx2, tx2),
            min(int(bot_y), max(gy2, ty2)),
        ]

    return items


def process_pdf(
    pdf_path: Path,
    kind: str,
    target_format: str,
    pages_dir: Path,
    api_key: str,
    model: str,
    dpi: int,
    pad_px: int,
) -> tuple[list[dict], dict]:
    doc = fitz.open(str(pdf_path))
    prompt = PROBLEM_PROMPT if kind == "problem" else ANSWER_PROMPT.format(format_upper=target_format.upper())
    schema = build_schema(kind)

    page_entries = []
    totals = {"pages_total": len(doc), "pages_sent": 0, "prompt_tokens": 0, "output_tokens": 0, "total_tokens": 0}

    for idx, page in enumerate(doc):
        page_num = idx + 1
        text = page.get_text() or ""
        if should_skip_text_page(text, kind, target_format):
            print(f"  [{kind}] page {page_num}/{len(doc)}: skipped (cover/other round)")
            continue

        pix = page.get_pixmap(dpi=dpi)
        img_bytes = pix.tobytes("png")
        img_filename = f"{kind}_p{page_num:02d}.png"
        img_path = pages_dir / img_filename
        img_path.write_bytes(img_bytes)

        with Image.open(img_path) as im:
            w, h = im.size

        print(f"  [{kind}] page {page_num}/{len(doc)} ({w}x{h}): calling {model}...")
        t0 = time.time()
        result, usage = call_gemini_vision(api_key, model, img_bytes, prompt, schema)
        dt = time.time() - t0

        in_tok = usage.get("promptTokenCount", 0)
        out_tok = usage.get("candidatesTokenCount", 0)
        tot_tok = usage.get("totalTokenCount", in_tok + out_tok)
        totals["pages_sent"] += 1
        totals["prompt_tokens"] += in_tok
        totals["output_tokens"] += out_tok
        totals["total_tokens"] += tot_tok

        items = []
        for raw in result.get("items", []):
            box_px = box_1000_to_px(raw.get("box_2d", []), w, h, pad_px=pad_px)
            if box_px is None:
                print(f"    [warn] skipping malformed box_2d for q={raw.get('question_number')}: {raw.get('box_2d')}")
                continue
            entry = {
                "question_number": int(raw["question_number"]),
                "box_px": box_px,  # [x1, y1, x2, y2]
            }
            if kind == "answer":
                entry["true_answer"] = str(raw.get("true_answer", "")).strip()
            items.append(entry)

        if kind == "problem":
            items = refine_problem_boxes_with_fitz(page, items, dpi, w, h, pad_px)

        print(
            f"    -> {len(items)} items detected in {dt:.1f}s "
            f"(in={in_tok}, out={out_tok}, total={tot_tok} tokens)"
        )
        page_entries.append({
            "kind": kind,
            "page_number": page_num,
            "image_file": f"pages/{img_filename}",
            "width": w,
            "height": h,
            "approved": False,
            "items": items,
        })

    return page_entries, totals


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect problem and answer bounding boxes from PDFs.")
    parser.add_argument("--problem-pdf", required=True, help="Path to problem PDF")
    parser.add_argument("--answer-pdf", default=None, help="Optional path to answer PDF")
    parser.add_argument("--year", required=True, help="Competition year (e.g. 2025)")
    parser.add_argument("--level", required=True, choices=["chapter", "school", "state", "national"])
    parser.add_argument("--format", required=True, choices=["sprint", "target", "team", "countdown"])
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--dpi", type=int, default=DEFAULT_DPI)
    parser.add_argument("--pad-px", type=int, default=8)
    args = parser.parse_args()

    api_key = load_gemini_api_key()
    stage_dir = DEFAULT_STAGING_ROOT / f"{args.year}_{args.level}_{args.format}"
    pages_dir = stage_dir / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)

    print(f"Staging directory: {stage_dir}")
    print(f"Model: {args.model}, DPI: {args.dpi}, Pad: {args.pad_px}px\n")

    prob_pages, prob_totals = process_pdf(
        Path(args.problem_pdf), "problem", args.format, pages_dir, api_key, args.model, args.dpi, args.pad_px
    )
    if args.answer_pdf:
        ans_pages, ans_totals = process_pdf(
            Path(args.answer_pdf), "answer", args.format, pages_dir, api_key, args.model, args.dpi, args.pad_px
        )
    else:
        ans_pages = []
        ans_totals = {"pages_total": 0, "pages_sent": 0, "prompt_tokens": 0, "output_tokens": 0, "total_tokens": 0}

    manifest = {
        "year": str(args.year),
        "level": args.level,
        "format": args.format,
        "problem_pdf": str(args.problem_pdf),
        "answer_pdf": str(args.answer_pdf) if args.answer_pdf else None,
        "dpi": args.dpi,
        "model": args.model,
        "pages": prob_pages + ans_pages,
    }
    manifest_path = stage_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    in_tok = prob_totals["prompt_tokens"] + ans_totals["prompt_tokens"]
    out_tok = prob_totals["output_tokens"] + ans_totals["output_tokens"]
    tot_tok = prob_totals["total_tokens"] + ans_totals["total_tokens"]
    est_cost = (in_tok / 1_000_000) * PRICE_INPUT_PER_M + (out_tok / 1_000_000) * PRICE_OUTPUT_PER_M

    prob_qnums = sorted(i["question_number"] for p in prob_pages for i in p["items"])
    ans_qnums = sorted(i["question_number"] for p in ans_pages for i in p["items"])

    print("\n" + "=" * 68)
    print("DETECTION BENCHMARK SUMMARY")
    print("=" * 68)
    print(f"Pages sent to Vision: {prob_totals['pages_sent']} problem + {ans_totals['pages_sent']} answer")
    print(f"Problems detected: {len(prob_qnums)} -> {prob_qnums}")
    print(f"Answers detected:  {len(ans_qnums)} -> {ans_qnums}")
    print(f"Tokens: input={in_tok:,}, output={out_tok:,}, total={tot_tok:,}")
    print(f"Estimated cost (@ ${PRICE_INPUT_PER_M}/1M in, ${PRICE_OUTPUT_PER_M}/1M out): ${est_cost:.5f}")
    print(f"Manifest saved to: {manifest_path}")


if __name__ == "__main__":
    main()
