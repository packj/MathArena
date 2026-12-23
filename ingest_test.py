#!/usr/bin/env python3
"""
Unified Test Ingestion Pipeline for MathArena.

Given a test PDF on the command line, guides the user through:
  1. Selecting test type (mathcounts, aime, amc, vamo, mock, saved custom, or other)
     and capturing/persisting custom vision instructions for new test types.
  2. Rendering PDF pages and detecting problem/answer bounding boxes with Gemini Vision.
  3. Optional browser-based box/answer review via `review_boxes.py`.
  4. Extracting problem text (for tagging, hints, solutions, search) from cropped PNGs.
  5. Assigning canonical classification + primary/secondary topic leaves (topic_tree_v2.json)
     and estimating initial problem difficulty/hardness.
  6. Generating MathJax hints and step-by-step solutions with answer cross-check.
  7. Rendering a local HTML review summary (`review_summary.html`) and, with `--commit`,
     uploading cropped PNGs to S3 and writing all metadata to MySQL.

Usage:
  .venv/bin/python ingest_test.py path/to/test.pdf
  .venv/bin/python ingest_test.py path/to/test.pdf --answer-pdf path/to/answers.pdf
  .venv/bin/python ingest_test.py path/to/test.pdf --type amc --year 2025 --level amc10 --format amc --commit
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import boto3
import sqlalchemy

import apply_problem_text
import db_aws
import publish_test
from utils import ensure_contribution_tables

REPO_ROOT = Path(__file__).resolve().parent
TEST_TYPES_PATH = REPO_ROOT / "test_types.json"
BUILTIN_ORDER = ["mathcounts", "aime", "amc", "vamo", "mock"]
DEFAULT_MODEL = "gemini-2.5-flash"
DEFAULT_LITE_MODEL = "gemini-flash-lite-latest"
DEFAULT_AI_USERNAME = "MathArena_AI"


# ---------------------------------------------------------------------------
# Page-range parsing helpers
# ---------------------------------------------------------------------------

def parse_page_spec(spec: Optional[str], max_pages: Optional[int] = None) -> Optional[List[int]]:
    """Parse a 1-indexed page spec like '2-5', '1,3,5-7', or 'all'/'' into a sorted list of ints.

    Returns None when spec is empty or 'all' (meaning process all pages automatically).
    """
    if spec is None:
        return None
    cleaned = spec.strip().lower()
    if not cleaned or cleaned == "all":
        return None

    pages: set[int] = set()
    for part in cleaned.split(","):
        token = part.strip()
        if not token:
            continue
        if "-" in token:
            bounds = token.split("-", 1)
            if len(bounds) != 2 or not bounds[0].strip().isdigit() or not bounds[1].strip().isdigit():
                raise ValueError(f"Invalid page range '{token}' in '{spec}'. Use e.g. '2-5' or '1,3,5-7'.")
            start, end = int(bounds[0].strip()), int(bounds[1].strip())
            if start < 1 or end < 1 or start > end:
                raise ValueError(f"Invalid page range '{token}' in '{spec}': start/end must be >= 1 and start <= end.")
            pages.update(range(start, end + 1))
        else:
            if not token.isdigit():
                raise ValueError(f"Invalid page number '{token}' in '{spec}'. Use e.g. '2-5' or '1,3,5-7'.")
            num = int(token)
            if num < 1:
                raise ValueError(f"Page numbers must be >= 1 (got {num} in '{spec}').")
            pages.add(num)

    if not pages:
        return None

    ordered = sorted(pages)
    if max_pages is not None:
        out_of_range = [p for p in ordered if p > max_pages]
        if out_of_range:
            raise ValueError(
                f"Page(s) {out_of_range} out of range for PDF with {max_pages} page(s)."
            )
    return ordered


def _get_pdf_page_count(pdf_path: Path) -> Optional[int]:
    """Return page count of a PDF using PyMuPDF, or None if unavailable."""
    try:
        import fitz
        with fitz.open(str(pdf_path)) as doc:
            return len(doc)
    except Exception:
        return None


def _prompt_page_spec(label: str, pdf_path: Path, cli_spec: Optional[str]) -> Optional[List[int]]:
    """Parse CLI page spec or interactively prompt the user for pages."""
    page_count = _get_pdf_page_count(pdf_path)
    if cli_spec is not None:
        return parse_page_spec(cli_spec, max_pages=page_count)

    range_hint = f"1-{page_count}" if page_count else "1-N"
    while True:
        raw = input(
            f"{label} pages for {pdf_path.name} ({range_hint}, e.g. '2-5' or '1,3,5') [all]: "
        ).strip()
        try:
            return parse_page_spec(raw, max_pages=page_count)
        except ValueError as exc:
            print(f"  {exc}")


# ---------------------------------------------------------------------------
# Test-type registry & interactive prompts
# ---------------------------------------------------------------------------

def load_test_types(path: Optional[Path] = None) -> Dict[str, Dict[str, Any]]:
    """Load persisted test-type profiles from JSON."""
    target = path or TEST_TYPES_PATH
    if not target.exists():
        return {}
    return json.loads(target.read_text(encoding="utf-8"))


def save_test_types(types: Dict[str, Dict[str, Any]], path: Optional[Path] = None) -> None:
    """Persist test-type profiles to JSON."""
    target = path or TEST_TYPES_PATH
    target.write_text(json.dumps(types, indent=2) + "\n", encoding="utf-8")


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", text.strip().lower()).strip("_")
    return slug or "custom"


def prompt_multiline_or_line(prompt_text: str) -> str:
    """Prompt for instructions; supports single line or blank-line-terminated multi-line."""
    print(prompt_text)
    val = input("> ").strip()
    return val


def _maybe_customize_instructions(
    key: str,
    profile: Dict[str, Any],
    types: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    """Show stored vision instructions and let the user keep, append to, or replace them."""
    current = (profile.get("vision_instructions") or "").strip()
    print(f"\nStored vision instructions for '{key}':")
    print(f"  {current or '(none)'}")
    choice = input("Press Enter to use these, or type extra/new instructions (prefix with 'save:' to update default): ").strip()
    if not choice:
        return profile

    updated = dict(profile)
    if choice.lower().startswith("save:"):
        new_instr = choice[5:].strip()
        updated["vision_instructions"] = new_instr
        types[key] = updated
        save_test_types(types)
        print(f"Updated default instructions for '{key}' in {TEST_TYPES_PATH.name}.")
    else:
        updated["vision_instructions"] = f"{current}\n{choice}".strip() if current else choice
    return updated


def select_or_create_test_type(
    cli_type: Optional[str],
    types: Dict[str, Dict[str, Any]],
) -> Tuple[str, Dict[str, Any]]:
    """Select a test type (from CLI or interactive menu) and create/save if new."""
    if cli_type:
        key = _slugify(cli_type)
        if key in types:
            return key, types[key]
        print(f"\nTest type '{key}' has not been seen before.")
        return _create_new_test_type(key, types)

    ordered_keys = [k for k in BUILTIN_ORDER if k in types] + [
        k for k in sorted(types) if k not in BUILTIN_ORDER
    ]
    print("\nSelect the type of test:")
    for idx, k in enumerate(ordered_keys, start=1):
        disp = types[k].get("display_name", k)
        print(f"  {idx}. {k} ({disp})")
    other_idx = len(ordered_keys) + 1
    print(f"  {other_idx}. other (new type)")

    while True:
        raw = input(f"Enter choice [1-{other_idx}] or name: ").strip()
        if not raw:
            continue
        if raw.isdigit():
            num = int(raw)
            if 1 <= num <= len(ordered_keys):
                key = ordered_keys[num - 1]
                return key, _maybe_customize_instructions(key, types[key], types)
            if num == other_idx:
                return _create_new_test_type(None, types)
        else:
            key = _slugify(raw)
            if key == "other":
                return _create_new_test_type(None, types)
            if key in types:
                return key, _maybe_customize_instructions(key, types[key], types)
            print(f"\nTest type '{key}' has not been seen before.")
            return _create_new_test_type(key, types)
        print("Invalid selection, please try again.")


def _create_new_test_type(
    preset_key: Optional[str],
    types: Dict[str, Dict[str, Any]],
) -> Tuple[str, Dict[str, Any]]:
    """Prompt user for new test type details and persist to test_types.json."""
    if preset_key:
        key = preset_key
        display_name = input(f"Display name for '{key}' [{key.upper()}]: ").strip() or key.upper()
    else:
        raw_name = input("Enter new test type name (e.g. 'hmmt', 'bmt'): ").strip()
        key = _slugify(raw_name)
        display_name = raw_name or key.upper()

    instructions = prompt_multiline_or_line(
        f"Enter vision model instructions specific to '{display_name}'\n"
        "(e.g., multiple choice A-E? answers in separate section at end? cover pages to skip?):"
    )
    mc_raw = input("Is this test multiple-choice? [y/N]: ").strip().lower()
    is_mc = mc_raw in ("y", "yes")

    ans_loc_raw = input(
        "Where are answers typically located? [1=separate PDF, 2=same PDF, 3=ask each time] (3): "
    ).strip()
    ans_loc = {"1": "separate_pdf", "2": "same_pdf"}.get(ans_loc_raw, "ask")

    req_lvl_raw = input("Does this test type have multiple levels/divisions per year? [y/N]: ").strip().lower()
    req_lvl = req_lvl_raw in ("y", "yes")

    profile = {
        "display_name": display_name,
        "vision_instructions": instructions,
        "answer_location": ans_loc,
        "is_multiple_choice": is_mc,
        "requires_level": req_lvl,
        "default_level": key if req_lvl else "",
        "default_format": key,
        "difficulty_model": "ai_estimate",
    }
    types[key] = profile
    save_test_types(types)
    print(f"Saved new test type '{key}' to {TEST_TYPES_PATH.name} for future runs.")
    return key, profile


def prompt_test_metadata(
    args: argparse.Namespace,
    pdf_path: Path,
    type_key: str,
    profile: Dict[str, Any],
) -> Tuple[
    str,
    str,
    str,
    Optional[Path],
    bool,
    Optional[Path],
    bool,
    Optional[List[int]],
    Optional[List[int]],
    Optional[List[int]],
]:
    """Gather year, level, format, answer/solutions PDFs, and optional explicit page selections."""
    year = args.year
    if not year:
        m = re.search(r"(19|20)\d{2}", pdf_path.name)
        default_year = m.group(0) if m else "2025"
        year = input(f"Test year [{default_year}]: ").strip() or default_year

    if args.level is not None:
        level = args.level
    elif not profile.get("requires_level", True):
        level = ""
    else:
        default_level = profile.get("default_level", type_key)
        choices = profile.get("levels") or []
        hint = f" ({'/'.join(choices)})" if choices else ""
        level = input(f"Level/division{hint} [{default_level}]: ").strip() or default_level

    default_fmt = profile.get("default_format", type_key)
    fmt = args.format or (input(f"Format [{default_fmt}]: ").strip() or default_fmt)

    answer_pdf: Optional[Path] = Path(args.answer_pdf).expanduser().resolve() if args.answer_pdf else None
    same_pdf_answers = bool(args.answers_in_same_pdf)

    if answer_pdf is None and not same_pdf_answers:
        if has_amc_answers_for_test(year, level, fmt):
            print(f"  Using official answers from {AMC_ANSWERS_CSV_PATH} (skipping answer PDF prompt).")
        else:
            loc = profile.get("answer_location", "ask")
            if loc == "same_pdf":
                same_pdf_answers = True
            else:
                ans_in = input(
                    "Answer key PDF path (leave blank if none, or type 'same' if answers are in this PDF): "
                ).strip()
                if ans_in.lower() == "same":
                    same_pdf_answers = True
                elif ans_in:
                    answer_pdf = Path(ans_in).expanduser().resolve()

    if answer_pdf is not None and not answer_pdf.exists():
        raise SystemExit(f"Answer PDF not found: {answer_pdf}")

    solutions_pdf: Optional[Path] = Path(args.solutions_pdf).expanduser().resolve() if args.solutions_pdf else None
    same_pdf_solutions = bool(args.solutions_in_same_pdf)

    if solutions_pdf is None and not same_pdf_solutions:
        sol_in = input(
            "Solutions PDF path (leave blank if none, or type 'same' if solutions are in this PDF): "
        ).strip()
        if sol_in.lower() == "same":
            same_pdf_solutions = True
        elif sol_in:
            solutions_pdf = Path(sol_in).expanduser().resolve()

    if solutions_pdf is not None and not solutions_pdf.exists():
        raise SystemExit(f"Solutions PDF not found: {solutions_pdf}")

    problem_pages: Optional[List[int]] = None
    answer_pages: Optional[List[int]] = None
    solution_pages: Optional[List[int]] = None

    ans_source_pdf = answer_pdf or (pdf_path if same_pdf_answers else None)
    sol_source_pdf = solutions_pdf or (pdf_path if same_pdf_solutions else None)

    any_cli_pages = any(
        x is not None for x in (args.problem_pages, args.answer_pages, args.solution_pages)
    )
    use_picker = bool(args.pick_pages)
    if not use_picker and not any_cli_pages and sys.stdin.isatty():
        pick_in = input("Open visual page picker in browser? [Y/n]: ").strip().lower()
        use_picker = pick_in in ("", "y", "yes")

    if use_picker:
        import select_pages

        # Group kinds by resolved PDF path so shared PDFs open in a single picker window
        modes_by_pdf: Dict[Path, List[str]] = {}
        modes_by_pdf.setdefault(pdf_path.resolve(), []).append("problem")
        if ans_source_pdf is not None:
            modes_by_pdf.setdefault(ans_source_pdf.resolve(), []).append("answer")
        if sol_source_pdf is not None:
            modes_by_pdf.setdefault(sol_source_pdf.resolve(), []).append("solution")

        picked_any = False
        for target_pdf, modes in modes_by_pdf.items():
            picked = select_pages.pick_pages_for_pdf(target_pdf, modes=modes)
            if picked is None:
                continue
            picked_any = True
            if "problem" in picked:
                problem_pages = picked["problem"]
            if "answer" in picked:
                answer_pages = picked["answer"]
            if "solution" in picked:
                solution_pages = picked["solution"]

        if picked_any:
            print(
                f"  Selected pages -> problems: {problem_pages or 'all'}, "
                f"answers: {answer_pages or ('all' if ans_source_pdf else 'none')}, "
                f"solutions: {solution_pages or ('all' if sol_source_pdf else 'none')}"
            )
            return (
                year,
                level,
                fmt,
                answer_pdf,
                same_pdf_answers,
                solutions_pdf,
                same_pdf_solutions,
                problem_pages,
                answer_pages,
                solution_pages,
            )

    problem_pages = _prompt_page_spec("Problem", pdf_path, args.problem_pages)

    if ans_source_pdf is not None:
        answer_pages = _prompt_page_spec("Answer", ans_source_pdf, args.answer_pages)
    elif args.answer_pages is not None:
        answer_pages = parse_page_spec(args.answer_pages)

    if sol_source_pdf is not None:
        solution_pages = _prompt_page_spec("Solution", sol_source_pdf, args.solution_pages)
    elif args.solution_pages is not None:
        solution_pages = parse_page_spec(args.solution_pages)

    return (
        year,
        level,
        fmt,
        answer_pdf,
        same_pdf_answers,
        solutions_pdf,
        same_pdf_solutions,
        problem_pages,
        answer_pages,
        solution_pages,
    )


# ---------------------------------------------------------------------------
# Generalized Detection (reuses detect_boxes.py with test-type instructions)
# ---------------------------------------------------------------------------

def normalize_extracted_answer(raw: str) -> str:
    """Strip leading '$', trailing '%', thousands commas, and trailing units from an extracted answer."""
    ans = str(raw or "").strip()
    if not ans:
        return ""
    # Strip surrounding LaTeX math delimiters if Gemini included them
    if len(ans) >= 2 and ans.startswith("$") and ans.endswith("$"):
        ans = ans[1:-1].strip()
    # Strip leading currency '$' and trailing '%'
    ans = re.sub(r"^\$\s*", "", ans)
    ans = re.sub(r"\s*%$", "", ans)
    # Remove thousands commas (e.g. 720,000 -> 720000) without touching list commas (1, 2)
    ans = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", ans)
    # Strip trailing unit words/exponents like "14 km", "12 in^3", "30 degrees"
    # (keep math constants/symbols like pi, sqrt, etc.)
    m = re.match(
        r"^(.+?)\s+(?:[a-zA-Z]{1,12}(?:\^\d+|\u00b2|\u00b3)?(?:/[a-zA-Z]+)?|degrees?|dollars?|cents?|hrs?|mins?|secs?)$",
        ans,
    )
    if m:
        candidate, unit_part = m.group(1).strip(), ans[len(m.group(1)):].strip().lower()
        if unit_part not in ("pi", "\\pi", "or", "and", "i") and re.search(r"\d", candidate):
            ans = candidate
    return ans.strip()


def detect_boxes_for_pdf(
    pdf_path: Path,
    kind: str,
    target_format: str,
    vision_instructions: str,
    pages_dir: Path,
    api_key: str,
    model: str,
    dpi: int,
    pad_px: int,
    detect_dpi: int = 140,
    pages: Optional[List[int]] = None,
    backend: str = "api",
    detect_batch_size: int = 5,
) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """Render PDF pages at `dpi` for crisp crops, and send `detect_dpi` image to Gemini Vision.

    If `pages` (1-indexed list) is provided, only those pages are processed and automatic
    cover/solution page skip heuristics are bypassed.
    """
    import fitz  # PyMuPDF
    from PIL import Image
    import detect_boxes

    doc = fitz.open(str(pdf_path))
    if pages is not None:
        out_of_range = [p for p in pages if p < 1 or p > len(doc)]
        if out_of_range:
            raise ValueError(
                f"Requested {kind} page(s) {out_of_range} out of range for {pdf_path.name} ({len(doc)} pages)."
            )
        selected_indices = [p - 1 for p in pages]
    else:
        selected_indices = list(range(len(doc)))

    if kind == "problem":
        base_prompt = (
            detect_boxes.PROBLEM_PROMPT
            + "\n\nIMPORTANT: If this page is an Answer Key or Worked Solutions page "
            "(containing solutions/explanations rather than blank test problems), "
            "return an empty `items` list []."
        )
    elif target_format.lower() in ("sprint", "target", "team"):
        base_prompt = detect_boxes.ANSWER_PROMPT.format(format_upper=target_format.upper())
    else:
        base_prompt = (
            "You are detecting bounding boxes and extracting answers from a math competition answer key page.\n"
            "If this page is an Answer Key (even if labeled Sprint/Target/Part/etc.), find every numbered answer "
            "(`question_number`, `box_2d` in [ymin, xmin, ymax, xmax] normalized 0..1000, and `true_answer` without the question number).\n"
            "If this page is NOT an answer key (e.g., cover, blank problems, or worked solutions), return an empty `items` list []."
        )
    if vision_instructions:
        prompt = f"{base_prompt}\n\nTEST-SPECIFIC INSTRUCTIONS:\n{vision_instructions}\n"
    else:
        prompt = base_prompt

    schema = detect_boxes.build_schema(kind)
    page_entries: List[Dict[str, Any]] = []
    totals = {"pages_total": len(doc), "pages_sent": 0, "prompt_tokens": 0, "output_tokens": 0, "total_tokens": 0}

    def _build_page_entry(page_obj, page_num: int, img_filename: str, w: int, h: int, text: str, result: Dict[str, Any]) -> Dict[str, Any]:
        items = []
        for raw in result.get("items", []):
            box_px = detect_boxes.box_1000_to_px(raw.get("box_2d", []), w, h, pad_px=pad_px)
            if box_px is None:
                continue
            entry: Dict[str, Any] = {
                "question_number": int(raw["question_number"]),
                "box_px": box_px,
            }
            if kind == "answer":
                entry["true_answer"] = normalize_extracted_answer(raw.get("true_answer", ""))
            items.append(entry)

        if kind == "problem":
            items = detect_boxes.refine_problem_boxes_with_fitz(page_obj, items, dpi, w, h, pad_px)

        # In mock tests with Sprint (1-30) + Target (1-8), offset Target 1-8 -> 31-38 deterministically
        if target_format.lower() == "mock" and "target" in text.lower() and "sprint" not in text.lower():
            for entry in items:
                if 1 <= entry["question_number"] <= 8:
                    entry["question_number"] += 30

        return {
            "kind": kind,
            "page_number": page_num,
            "image_file": f"pages/{img_filename}",
            "width": w,
            "height": h,
            "approved": False,
            "items": items,
        }

    rendered_pages: List[Tuple[Any, int, str, int, int, str, bytes]] = []
    for idx in selected_indices:
        page = doc[idx]
        page_num = idx + 1
        text = page.get_text() or ""
        if pages is None:
            if detect_boxes.should_skip_text_page(text, kind, target_format):
                print(f"  [{kind}] page {page_num}/{len(doc)}: skipped (cover/other round)")
                continue
            if kind == "answer" and "solution" in text.lower() and "answer key" not in text.lower():
                print(f"  [{kind}] page {page_num}/{len(doc)}: skipped (solutions page)")
                continue

        pix = page.get_pixmap(dpi=dpi)
        img_bytes = pix.tobytes("png")
        img_filename = f"{kind}_p{page_num:02d}.png"
        img_path = pages_dir / img_filename
        img_path.write_bytes(img_bytes)

        with Image.open(img_path) as im:
            w, h = im.size

        # Send a lighter downscaled PNG for problem box detection; keep full DPI for cramped answer keys
        if kind == "problem" and 0 < detect_dpi < dpi:
            detect_bytes = page.get_pixmap(dpi=detect_dpi).tobytes("png")
        else:
            detect_bytes = img_bytes

        rendered_pages.append((page, page_num, img_filename, w, h, text, detect_bytes))

    if backend == "agy" and detect_batch_size > 1 and rendered_pages:
        import tempfile
        import agy_backend

        batch_schema = {
            "type": "OBJECT",
            "properties": {
                "pages": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "page_number": {"type": "INTEGER"},
                            **schema["properties"],
                        },
                        "required": ["page_number", *schema["required"]],
                    },
                }
            },
            "required": ["pages"],
        }
        with tempfile.TemporaryDirectory(prefix="matharena_detect_") as td:
            tmp_dir = Path(td)
            for i in range(0, len(rendered_pages), detect_batch_size):
                chunk = rendered_pages[i : i + detect_batch_size]
                img_paths: List[Path] = []
                mapping_lines: List[str] = []
                for _page, pnum, _fname, _w, _h, _txt, dbytes in chunk:
                    tp = tmp_dir / f"{kind}_p{pnum:02d}.png"
                    tp.write_bytes(dbytes)
                    img_paths.append(tp)
                    mapping_lines.append(f"- Page {pnum}: `{tp.resolve()}`")

                batch_prompt = (
                    f"{prompt}\n\n"
                    f"BATCH TASK: Analyze ALL {len(chunk)} PDF page images below and return a `pages` array "
                    f"containing one entry per page with its exact `page_number`:\n"
                    + "\n".join(mapping_lines)
                )
                print(
                    f"  [{kind}] batch p{chunk[0][1]}..p{chunk[-1][1]} ({len(chunk)} pages): calling {model} (agy)..."
                )
                t0 = time.time()
                parsed, usage = agy_backend.call_agy_json(
                    batch_prompt, batch_schema, model=model, image_paths=img_paths, timeout_sec=240
                )
                dt = time.time() - t0
                in_tok = usage.get("promptTokenCount", 0)
                out_tok = usage.get("candidatesTokenCount", 0)
                tot_tok = usage.get("totalTokenCount", in_tok + out_tok)
                totals["pages_sent"] += len(chunk)
                totals["prompt_tokens"] += in_tok
                totals["output_tokens"] += out_tok
                totals["total_tokens"] += tot_tok

                by_p = {int(p["page_number"]): p for p in parsed.get("pages", [])}
                total_items = 0
                for page_obj, pnum, fname, w, h, txt, _db in chunk:
                    res = by_p.get(pnum, {"items": []})
                    entry = _build_page_entry(page_obj, pnum, fname, w, h, txt, res)
                    total_items += len(entry["items"])
                    page_entries.append(entry)
                print(f"    -> {total_items} items across {len(chunk)} pages in {dt:.1f}s ({tot_tok} tokens)")
        return page_entries, totals

    for page, page_num, img_filename, w, h, text, detect_bytes in rendered_pages:
        print(f"  [{kind}] page {page_num}/{len(doc)} ({w}x{h}): calling {model} ({backend})...")
        t0 = time.time()
        if backend == "agy":
            import agy_backend
            result, usage = agy_backend.call_agy_vision_bytes(detect_bytes, prompt, schema, model=model)
        else:
            result, usage = detect_boxes.call_gemini_vision(api_key, model, detect_bytes, prompt, schema)
        dt = time.time() - t0

        in_tok = usage.get("promptTokenCount", 0)
        out_tok = usage.get("candidatesTokenCount", 0)
        tot_tok = usage.get("totalTokenCount", in_tok + out_tok)
        totals["pages_sent"] += 1
        totals["prompt_tokens"] += in_tok
        totals["output_tokens"] += out_tok
        totals["total_tokens"] += tot_tok

        entry = _build_page_entry(page, page_num, img_filename, w, h, text, result)
        print(f"    -> {len(entry['items'])} items in {dt:.1f}s ({tot_tok} tokens)")
        page_entries.append(entry)

    return page_entries, totals


# ---------------------------------------------------------------------------
# Enrichment steps: Text, Tags + Difficulty, Hints + Solutions
# ---------------------------------------------------------------------------

def extract_texts_for_problems(
    problems: Dict[int, Dict[str, Any]],
    crops_dir: Path,
    vision_instructions: str,
    is_mc: bool,
    api_key: str,
    model: str,
    cache_path: Path,
    backend: str = "api",
    ocr_batch_size: int = 5,
) -> Dict[int, Dict[str, Any]]:
    """Extract problem_text and figure metadata from locally cropped PNGs (resumable)."""
    import extract_problem_text

    results: Dict[int, Dict[str, Any]] = {}
    if cache_path.exists():
        results = {int(k): v for k, v in json.loads(cache_path.read_text(encoding="utf-8")).items()}

    prompt = extract_problem_text.EXTRACTION_PROMPT
    if is_mc:
        prompt += "\nNote: This is a multiple-choice problem. Include all answer choices (A)-(E) cleanly formatted in problem_text."
    if vision_instructions:
        prompt += f"\nTest-specific context: {vision_instructions}"

    text_schema = {
        "type": "OBJECT",
        "properties": {
            "problem_text": {"type": "STRING"},
            "has_essential_figure": {"type": "BOOLEAN"},
            "figure_description": {"type": "STRING"},
            "confidence": {"type": "STRING", "enum": ["high", "medium", "low"]},
            "notes": {"type": "STRING"},
        },
        "required": ["problem_text", "has_essential_figure", "figure_description", "confidence", "notes"],
    }

    pending: List[Tuple[int, Path]] = []
    for q in sorted(problems):
        crop_path = crops_dir / f"q_{q:04d}.png"
        if not crop_path.exists():
            crop_bytes = publish_test.render_item_png_bytes(problems[q])
            crop_path.write_bytes(crop_bytes)
        if q not in results:
            pending.append((q, crop_path))

    if not pending:
        return results

    if backend == "agy" and ocr_batch_size > 1:
        import agy_backend

        batch_schema = {
            "type": "OBJECT",
            "properties": {
                "items": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "question_number": {"type": "INTEGER"},
                            **text_schema["properties"],
                        },
                        "required": ["question_number", *text_schema["required"]],
                    },
                }
            },
            "required": ["items"],
        }
        for i in range(0, len(pending), ocr_batch_size):
            chunk = pending[i : i + ocr_batch_size]
            mapping_lines = "\n".join(f"- Q{q}: `{p.resolve()}`" for q, p in chunk)
            batch_prompt = (
                f"{prompt}\n\n"
                f"BATCH TASK: Extract the problem data for ALL {len(chunk)} images below, "
                f"returning an `items` array with one object per problem and its exact `question_number`:\n"
                f"{mapping_lines}"
            )
            print(f"  [text] batch Q{chunk[0][0]}..Q{chunk[-1][0]} ({len(chunk)} crops, agy)...")
            t0 = time.time()
            pred, usage = agy_backend.call_agy_json(
                batch_prompt,
                batch_schema,
                model=model,
                image_paths=[p for _, p in chunk],
                timeout_sec=240,
            )
            print(f"    -> {len(pred.get('items', []))} texts in {time.time()-t0:.1f}s ({usage.get('totalTokenCount', 0)} tokens)")
            by_q = {int(it["question_number"]): it for it in pred.get("items", [])}
            for q, _p in chunk:
                if q in by_q:
                    entry = dict(by_q[q])
                    entry.pop("question_number", None)
                    results[q] = entry
            cache_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
        return results

    for q, crop_path in pending:
        print(f"  [text] Q{q} ({backend})...")
        if backend == "agy":
            import agy_backend
            pred, _usage = agy_backend.call_agy_json(prompt, text_schema, model=model, image_path=crop_path)
        else:
            crop_bytes = crop_path.read_bytes()
            pred, _usage = extract_problem_text.call_gemini_vision(
                api_key, model, prompt, crop_bytes, "image/png"
            )
        results[q] = pred
        cache_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    return results


def _call_gemini_topics_and_diff_batch(
    api_key: str,
    model: str,
    sys_prompt: str,
    batch_items: List[Tuple[int, str]],
    test_label: str,
    max_retries: int = 4,
    backend: str = "api",
) -> Dict[int, Dict[str, Any]]:
    """Classify a batch of problems into topic_tree_v2 + rate difficulty 1-10 in one call."""
    import requests
    import categorize_problems_text

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    joined = "\n\n---\n\n".join(msg for _, msg in batch_items)
    prompt = (
        f"{sys_prompt}\n\n"
        f"ADDITIONAL TASK: For each problem below ({test_label}), ALSO rate its competition math difficulty "
        "on an integer scale from 1 (very easy middle-school warm-up) to 10 (hard late AIME / Olympiad).\n"
        "Return a JSON object with an `items` array containing one entry per problem, preserving `question_number`."
    )
    response_schema = {
        "type": "OBJECT",
        "properties": {
            "items": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "question_number": {"type": "INTEGER"},
                        "primary_id": {"type": "STRING"},
                        "secondary_ids": {"type": "ARRAY", "items": {"type": "STRING"}},
                        "confidence": {"type": "STRING", "enum": ["high", "medium", "low"]},
                        "reasoning": {"type": "STRING"},
                        "difficulty_1_to_10": {"type": "INTEGER"},
                        "difficulty_rationale": {"type": "STRING"},
                    },
                    "required": [
                        "question_number", "primary_id", "secondary_ids",
                        "confidence", "difficulty_1_to_10",
                    ],
                },
            }
        },
        "required": ["items"],
    }
    if backend == "agy":
        import agy_backend
        t0 = time.time()
        parsed, usage = agy_backend.call_agy_json(
            f"{prompt}\n\n{joined}", response_schema, model=model, max_retries=max_retries
        )
        print(f"    -> {len(parsed.get('items', []))} tags in {time.time()-t0:.1f}s ({usage.get('totalTokenCount', 0)} tokens)")
        return {int(item["question_number"]): item for item in parsed.get("items", [])}

    payload = {
        "system_instruction": {"parts": [{"text": prompt}]},
        "contents": [{"parts": [{"text": joined}]}],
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
            time.sleep(2 ** (attempt + 1))
            continue
        resp.raise_for_status()
        raw = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        parsed = categorize_problems_text.parse_gemini_json(raw)
        return {int(item["question_number"]): item for item in parsed.get("items", [])}
    raise RuntimeError(f"Gemini batch topic+difficulty failed after {max_retries} retries.")


AMC_ELO_PATH = REPO_ROOT / "amc_elo_ratings.json"
AMC_ANSWERS_CSV_PATH = Path("/home/packj/doc/AMC/amc_answers.csv")
_AMC_ELO_CACHE: Optional[Dict[str, float]] = None
_AMC_ANSWERS_CACHE: Optional[Dict[Tuple[str, str, str, int], str]] = None


def _load_amc_answers_map() -> Dict[Tuple[str, str, str, int], str]:
    global _AMC_ANSWERS_CACHE
    if _AMC_ANSWERS_CACHE is None:
        _AMC_ANSWERS_CACHE = {}
        if AMC_ANSWERS_CSV_PATH.exists():
            import csv
            with AMC_ANSWERS_CSV_PATH.open("r", encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    key = (
                        str(row.get("year", "")).strip(),
                        str(row.get("level", "")).strip().lower(),
                        str(row.get("format", "")).strip().lower(),
                        int(row["question_number"]),
                    )
                    _AMC_ANSWERS_CACHE[key] = str(row.get("true_answer", "")).strip()
    return _AMC_ANSWERS_CACHE


def lookup_amc_answer(year: str, level: str, fmt: str, qnum: int) -> Optional[str]:
    """Look up official AMC/AIME answer from amc_answers.csv, if available."""
    return _load_amc_answers_map().get(
        (str(year).strip(), str(level).strip().lower(), str(fmt).strip().lower(), int(qnum))
    )


def has_amc_answers_for_test(year: str, level: str, fmt: str) -> bool:
    """Return True if amc_answers.csv contains any answers for (year, level, format)."""
    target = (str(year).strip(), str(level).strip().lower(), str(fmt).strip().lower())
    return any(k[:3] == target for k in _load_amc_answers_map())


def _load_amc_elo_map() -> Dict[str, float]:
    global _AMC_ELO_CACHE
    if _AMC_ELO_CACHE is None:
        if AMC_ELO_PATH.exists():
            data = json.loads(AMC_ELO_PATH.read_text(encoding="utf-8"))
            _AMC_ELO_CACHE = {str(k): float(v) for k, v in (data.get("ratings") or {}).items()}
        else:
            _AMC_ELO_CACHE = {}
    return _AMC_ELO_CACHE


def lookup_amc_elo(year: str, level: str, fmt: str, qnum: int) -> Optional[float]:
    """Look up Po-Shen Loh empirical Elo rating for an AMC/AIME problem, if available."""
    elo_map = _load_amc_elo_map()
    if not elo_map:
        return None
    f = str(fmt or "").strip().lower()
    lvl = str(level or "").strip().lower()
    y = str(year or "").strip()
    if f == "amc":
        if lvl == "8":
            key = f"amc8:{y}:{qnum}"
        elif lvl in ("10a", "10b"):
            key = f"amc10:{y}{lvl[-1].upper()}:{qnum}"
        elif lvl == "10":
            key = f"amc10:{y}:{qnum}"
        elif lvl in ("12a", "12b"):
            key = f"amc12:{y}{lvl[-1].upper()}:{qnum}"
        elif lvl == "12":
            key = f"amc12:{y}:{qnum}"
        else:
            return None
    elif f == "aime":
        if lvl in ("1", "i"):
            key = f"aime:{y}I:{qnum}"
        elif lvl in ("2", "ii"):
            key = f"aime:{y}II:{qnum}"
        elif lvl == "":
            key = f"aime:{y}:{qnum}"
        else:
            return None
    else:
        return None
    return elo_map.get(key)


def psl_elo_to_hardness(elo: float) -> float:
    """Calibrate Po-Shen Loh Elo (scale=400) to MathArena initial_hardness (ELO_SCALE=50)."""
    return round(max(10.0, (float(elo) - 600.0) / 8.0), 2)


def difficulty_to_hardness(
    diff_1_to_10: int,
    qnum: int,
    level: str,
    fmt: str,
    difficulty_model: str,
    year: str = "",
) -> float:
    """Convert difficulty into MathArena's initial_hardness scale (centered ~50)."""
    psl_elo = lookup_amc_elo(year, level, fmt, qnum)
    if psl_elo is not None:
        return psl_elo_to_hardness(psl_elo)
    if difficulty_model == "mathcounts_points":
        import ratings
        return float(ratings.compute_initial_hardness(qnum, level, fmt))
    return round(15.0 + (diff_1_to_10 - 1) * 12.0, 2)


def assign_topics_and_difficulty(
    problems: Dict[int, Dict[str, Any]],
    texts: Dict[int, Dict[str, Any]],
    profile: Dict[str, Any],
    level: str,
    fmt: str,
    api_key: str,
    model: str,
    cache_path: Path,
    batch_size: int = 10,
    backend: str = "api",
    year: str = "",
) -> Dict[int, Dict[str, Any]]:
    """Assign classification, primary/secondary leaves from topic_tree_v2.json, and difficulty in batches."""
    import categorize_problems_text

    results: Dict[int, Dict[str, Any]] = {}
    if cache_path.exists():
        results = {int(k): v for k, v in json.loads(cache_path.read_text(encoding="utf-8")).items()}

    pending = [q for q in sorted(problems) if q not in results]
    if not pending:
        return results

    tree = categorize_problems_text.load_tree_v2()
    sys_prompt = categorize_problems_text.build_system_prompt(tree)
    leaves = tree["leaves"]
    valid_ids = set(leaves.keys())
    diff_model = profile.get("difficulty_model", "ai_estimate")
    test_label = profile.get("display_name", fmt)

    for i in range(0, len(pending), batch_size):
        chunk_qs = pending[i : i + batch_size]
        batch_items: List[Tuple[int, str]] = []
        for q in chunk_qs:
            t_rec = texts.get(q, {})
            ptext = (t_rec.get("problem_text") or "").strip()
            fig_desc = (t_rec.get("figure_description") or "").strip()
            user_msg = f"Problem #{q} (question_number={q}):\n{ptext}"
            if fig_desc and fig_desc.lower() != "none":
                user_msg += f"\nFigure description: {fig_desc}"
            batch_items.append((q, user_msg))

        print(f"  [tags+diff] batch Q{chunk_qs[0]}..Q{chunk_qs[-1]} ({len(chunk_qs)} problems, {backend})...")
        preds = _call_gemini_topics_and_diff_batch(
            api_key, model, sys_prompt, batch_items, test_label, backend=backend
        )

        for q in chunk_qs:
            pred = preds.get(q, {})
            primary = pred.get("primary_id")
            secondaries = [s for s in (pred.get("secondary_ids") or []) if s in valid_ids and s != primary]
            subtopics = ([primary] if primary in valid_ids else []) + secondaries

            top_cls = leaves[subtopics[0]]["classification"] if subtopics else None
            diff_score = max(1, min(10, int(pred.get("difficulty_1_to_10", 5))))
            psl_elo = lookup_amc_elo(year, level, fmt, q)
            hardness = difficulty_to_hardness(diff_score, q, level, fmt, diff_model, year=year)

            results[q] = {
                "classification": top_cls or "Misc",
                "primary_id": subtopics[0] if subtopics else None,
                "secondary_ids": subtopics[1:] if len(subtopics) > 1 else [],
                "subtopics": subtopics,
                "confidence": pred.get("confidence", "medium"),
                "reasoning": pred.get("reasoning", ""),
                "difficulty_1_to_10": diff_score,
                "difficulty_rationale": pred.get("difficulty_rationale", ""),
                "psl_elo": psl_elo,
                "hardness_source": "psl_elo" if psl_elo is not None else diff_model,
                "initial_hardness": hardness,
            }
        cache_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    return results


def extract_solutions_from_pdf(
    pdf_path: Path,
    vision_instructions: str,
    api_key: str,
    model: str,
    detect_dpi: int,
    cache_path: Path,
    max_retries: int = 4,
    pages: Optional[List[int]] = None,
    backend: str = "api",
) -> Dict[int, Dict[str, str]]:
    """Extract official solutions (and optional hint/answer) page-by-page from a PDF using lite Vision.

    If `pages` (1-indexed list) is provided, only those pages are sent to Gemini Vision.
    """
    if cache_path.exists():
        return {int(k): v for k, v in json.loads(cache_path.read_text(encoding="utf-8")).items()}

    import fitz  # PyMuPDF
    from PIL import Image
    import detect_boxes

    doc = fitz.open(str(pdf_path))
    if pages is not None:
        out_of_range = [p for p in pages if p < 1 or p > len(doc)]
        if out_of_range:
            raise ValueError(
                f"Requested solution page(s) {out_of_range} out of range for {pdf_path.name} ({len(doc)} pages)."
            )
        selected_indices = [p - 1 for p in pages]
    else:
        selected_indices = list(range(len(doc)))

    base_prompt = (
        "Extract any worked solutions on this math competition PDF page. "
        "For each solution, return its `question_number`, the full `solution` formatted cleanly with LaTeX/MathJax ($...$ / $$...$$), "
        "a concise 1-sentence `hint` derived from the solution's key idea, and `true_answer` if stated (otherwise empty string). "
        "If this page has no worked solutions (e.g., cover or problems-only page), return an empty `items` array."
    )
    if vision_instructions:
        base_prompt += f"\nTest-specific context: {vision_instructions}"

    schema = {
        "type": "OBJECT",
        "properties": {
            "items": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "question_number": {"type": "INTEGER"},
                        "solution": {"type": "STRING"},
                        "hint": {"type": "STRING"},
                        "true_answer": {"type": "STRING"},
                    },
                    "required": ["question_number", "solution", "hint"],
                },
            }
        },
        "required": ["items"],
    }

    extracted: Dict[int, Dict[str, str]] = {}
    for idx in selected_indices:
        page = doc[idx]
        page_num = idx + 1
        img_bytes = page.get_pixmap(dpi=detect_dpi).tobytes("png")
        print(f"  [solutions] page {page_num}/{len(doc)}: calling {model} ({backend})...")
        if backend == "agy":
            import agy_backend
            res, _usage = agy_backend.call_agy_vision_bytes(
                img_bytes, base_prompt, schema, model=model, max_retries=max_retries
            )
        else:
            res, _usage = detect_boxes.call_gemini_vision(
                api_key, model, img_bytes, base_prompt, schema, max_retries=max_retries
            )
        for item in res.get("items", []):
            qnum = int(item["question_number"])
            sol_text = str(item.get("solution", "")).strip()
            if not sol_text:
                continue
            # Append if a solution spans two pages
            if qnum in extracted:
                extracted[qnum]["solution"] += "\n\n" + sol_text
            else:
                extracted[qnum] = {
                    "solution": sol_text,
                    "hint": str(item.get("hint", "")).strip(),
                    "true_answer": normalize_extracted_answer(item.get("true_answer", "")),
                }

    cache_path.write_text(json.dumps(extracted, indent=2), encoding="utf-8")
    return extracted


def generate_hints_for_problems(
    problems: Dict[int, Dict[str, Any]],
    answers: Dict[int, Dict[str, Any]],
    texts: Dict[int, Dict[str, Any]],
    api_key: str,
    model: str,
    cache_path: Path,
    extracted_solutions: Optional[Dict[int, Dict[str, str]]] = None,
    backend: str = "api",
    solution_mode: str = "rewrite",
    is_mc: bool = False,
    hint_batch_size: int = 9,
) -> Dict[int, Dict[str, Any]]:
    """Generate original AI hints/solutions (optionally rewriting PDF reference solutions)."""
    import generate_hints_solutions

    results: Dict[int, Dict[str, Any]] = {}
    if cache_path.exists():
        results = {int(k): v for k, v in json.loads(cache_path.read_text(encoding="utf-8")).items()}

    extracted_solutions = extracted_solutions or {}
    hint_schema = {
        "type": "OBJECT",
        "properties": {
            "hint": {"type": "STRING"},
            "solution": {"type": "STRING"},
            "final_answer": {"type": "STRING"},
            "confidence": {"type": "STRING", "enum": ["high", "medium", "low"]},
            "notes": {"type": "STRING"},
        },
        "required": ["hint", "solution", "final_answer", "confidence", "notes"],
    }

    pending: List[Tuple[int, str, str, str]] = []  # (q, user_msg, true_ans, source)
    for q in sorted(problems):
        if q in results:
            continue
        ext = extracted_solutions.get(q) if extracted_solutions else None
        if solution_mode == "copy" and ext and ext.get("solution"):
            results[q] = {
                "hint": ext.get("hint", ""),
                "solution": ext["solution"],
                "final_answer": ext.get("true_answer", ""),
                "confidence": "high",
                "answer_matches": None,
                "source": "pdf",
            }
            cache_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
            continue

        t_rec = texts.get(q, {})
        ptext = (t_rec.get("problem_text") or "").strip()
        fig_desc = (t_rec.get("figure_description") or "").strip()
        true_ans = (
            (answers.get(q, {}).get("true_answer") or "").strip()
            or (ext.get("true_answer", "").strip() if ext else "")
        )

        user_msg = f"Problem #{q} (question_number={q}):\n{ptext}"
        if fig_desc and fig_desc.lower() != "none":
            user_msg += f"\n\nFigure description: {fig_desc}"
        if true_ans:
            user_msg += f"\n\nOfficial answer (verify your solution reaches this): {true_ans}"
        if is_mc:
            user_msg += (
                "\n\nThis is a multiple-choice problem. Set `final_answer` to the single uppercase "
                "answer choice letter (A, B, C, D, or E)."
            )

        source = "ai"
        if solution_mode == "rewrite" and ext and ext.get("solution"):
            user_msg += (
                "\n\nReference solution outline (for mathematical accuracy ONLY — "
                "do NOT copy phrases or sentences verbatim; write a completely original, "
                "clear hint and step-by-step solution in your own words):\n"
                f"{ext['solution']}"
            )
            source = "ai_rewrite"
        pending.append((q, user_msg, true_ans, source))

    if not pending:
        return results

    if backend == "agy" and hint_batch_size > 1:
        import agy_backend

        batch_schema = {
            "type": "OBJECT",
            "properties": {
                "items": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "question_number": {"type": "INTEGER"},
                            **hint_schema["properties"],
                        },
                        "required": ["question_number", *hint_schema["required"]],
                    },
                }
            },
            "required": ["items"],
        }
        for i in range(0, len(pending), hint_batch_size):
            chunk = pending[i : i + hint_batch_size]
            joined = "\n\n---\n\n".join(msg for _, msg, _, _ in chunk)
            batch_prompt = (
                f"{generate_hints_solutions.SYSTEM_PROMPT}\n\n"
                f"BATCH TASK: Produce an original hint, step-by-step solution, and verified `final_answer` "
                f"for ALL {len(chunk)} problems below. Return an `items` array preserving each `question_number`.\n\n"
                f"{joined}"
            )
            print(f"  [hint+sol] batch Q{chunk[0][0]}..Q{chunk[-1][0]} ({len(chunk)} problems, agy)...")
            t0 = time.time()
            parsed, usage = agy_backend.call_agy_json(
                batch_prompt, batch_schema, model=model, timeout_sec=300
            )
            print(f"    -> {len(parsed.get('items', []))} solutions in {time.time()-t0:.1f}s ({usage.get('totalTokenCount', 0)} tokens)")
            by_q = {int(it["question_number"]): it for it in parsed.get("items", [])}
            for q, _msg, true_ans, source in chunk:
                pred = by_q.get(q)
                if not pred:
                    continue
                final_ans = str(pred.get("final_answer", "")).strip()
                ans_match = generate_hints_solutions._answers_match(final_ans, true_ans) if true_ans else None
                results[q] = {
                    "hint": pred.get("hint", ""),
                    "solution": pred.get("solution", ""),
                    "final_answer": final_ans,
                    "confidence": pred.get("confidence", "medium"),
                    "answer_matches": ans_match,
                    "source": source,
                }
            cache_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
        return results

    for q, user_msg, true_ans, source in pending:
        print(f"  [hint+sol] Q{q} ({backend}, {source})...")
        if backend == "agy":
            import agy_backend
            pred, _usage = agy_backend.call_agy_json(
                f"{generate_hints_solutions.SYSTEM_PROMPT}\n\n{user_msg}",
                hint_schema,
                model=model,
            )
        else:
            pred, _usage = generate_hints_solutions.call_gemini_text(
                api_key, model, generate_hints_solutions.SYSTEM_PROMPT, user_msg
            )
        final_ans = str(pred.get("final_answer", "")).strip()
        ans_match = generate_hints_solutions._answers_match(final_ans, true_ans) if true_ans else None

        results[q] = {
            "hint": pred.get("hint", ""),
            "solution": pred.get("solution", ""),
            "final_answer": final_ans,
            "confidence": pred.get("confidence", "medium"),
            "answer_matches": ans_match,
            "source": source,
        }
        cache_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    return results


# ---------------------------------------------------------------------------
# Review HTML & DB/S3 Commit
# ---------------------------------------------------------------------------

def write_review_html(
    out_path: Path,
    year: str,
    level: str,
    fmt: str,
    problems: Dict[int, Dict[str, Any]],
    answers: Dict[int, Dict[str, Any]],
    texts: Dict[int, Dict[str, Any]],
    topics: Dict[int, Dict[str, Any]],
    hints: Dict[int, Dict[str, Any]],
) -> None:
    """Write a self-contained HTML summary with MathJax for visual spot-checking."""
    cards = []
    for q in sorted(set(problems) | set(answers)):
        t = texts.get(q, {})
        top = topics.get(q, {})
        h = hints.get(q, {})
        ans = (answers.get(q, {}).get("true_answer") or h.get("final_answer") or "").strip()
        mismatch_badge = ""
        if h.get("answer_matches") is False:
            mismatch_badge = (
                f"<span style='background:#fee2e2;color:#991b1b;padding:2px 6px;border-radius:4px;'>"
                f"MISMATCH (AI={html.escape(str(h.get('final_answer','')))})</span>"
            )
        cards.append(f"""
        <div style="border:1px solid #cbd5e1;border-radius:8px;padding:16px;margin-bottom:16px;background:#fff;">
          <h3 style="margin-top:0;">Q{q} &mdash; Answer: <code>{html.escape(ans)}</code> {mismatch_badge}</h3>
          <div style="display:flex;gap:16px;flex-wrap:wrap;">
            <img src="crops/q_{q:04d}.png" style="max-width:420px;border:1px solid #e2e8f0;" />
            <div style="flex:1;min-width:280px;">
              <p><strong>Extracted Text:</strong><br>{html.escape(t.get('problem_text', ''))}</p>
              <p><strong>Classification:</strong> {html.escape(str(top.get('classification', '')))}
                 | <strong>Primary:</strong> {html.escape(str(top.get('primary_id', '')))}
                 | <strong>Secondary:</strong> {html.escape(str(top.get('secondary_ids', [])))}</p>
              <p><strong>Difficulty:</strong> {top.get('difficulty_1_to_10', '?')}/10
                 (initial_hardness={top.get('initial_hardness', '?')})</p>
              <p><strong>Hint:</strong> {html.escape(h.get('hint', ''))}</p>
              <details><summary><strong>Solution</strong></summary><p>{html.escape(h.get('solution', ''))}</p></details>
            </div>
          </div>
        </div>
        """)

    page = f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Ingestion Review: {html.escape(year)} {html.escape(level)} {html.escape(fmt)}</title>
  <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
</head>
<body style="font-family:system-ui,sans-serif;background:#f8fafc;padding:24px;max-width:1100px;margin:auto;">
  <h1>Ingestion Review: {html.escape(year)} {html.escape(level)} {html.escape(fmt)}</h1>
  <p>Problems: {len(problems)} | Answers: {len(answers)}</p>
  {''.join(cards)}
</body>
</html>
"""
    out_path.write_text(page, encoding="utf-8")


def commit_to_s3_and_db(
    year: str,
    level: str,
    fmt: str,
    problems: Dict[int, Dict[str, Any]],
    answers: Dict[int, Dict[str, Any]],
    texts: Dict[int, Dict[str, Any]],
    topics: Dict[int, Dict[str, Any]],
    hints: Dict[int, Dict[str, Any]],
    model: str,
    overwrite: bool,
) -> None:
    """Upload PNGs to S3 and write problems, problem_topics, problem_ai_metadata, problem_contributions."""
    s3_client = boto3.client("s3")
    engine = db_aws.sql_db
    all_qnums = sorted(set(problems) | set(answers))

    with engine.begin() as conn:
        ensure_contribution_tables(conn)
        apply_problem_text.ensure_ai_metadata_table(conn)
        existing_rows = conn.execute(
            sqlalchemy.text(
                "SELECT id, question_number FROM problems WHERE year=:y AND level=:l AND format=:f"
            ),
            {"y": year, "l": level, "f": fmt},
        ).fetchall()
        existing_by_q = {int(r[1]): int(r[0]) for r in existing_rows}

        for q in all_qnums:
            if q in existing_by_q and not overwrite:
                print(f"  [skip] Q{q} already in DB (id={existing_by_q[q]})")
                continue

            refs = publish_test.build_refs(year, level, fmt, q)
            q_ref = None
            a_ref = None
            true_ans = None

            if q in problems:
                q_bytes = publish_test.render_item_png_bytes(problems[q])
                s3_client.put_object(
                    Bucket=publish_test.S3_BUCKET, Key=refs["q_s3_key"], Body=q_bytes, ContentType="image/png"
                )
                q_ref = refs["question_ref"]

            if q in answers and answers[q].get("image_path") and answers[q].get("box_px"):
                a_bytes = publish_test.crop_png_bytes(answers[q]["image_path"], answers[q]["box_px"])
                s3_client.put_object(
                    Bucket=publish_test.S3_BUCKET, Key=refs["a_s3_key"], Body=a_bytes, ContentType="image/png"
                )
                a_ref = refs["answer_ref"]
                true_ans = answers[q].get("true_answer") or None
            elif q in answers and answers[q].get("true_answer"):
                true_ans = answers[q].get("true_answer") or None

            if not true_ans:
                fallback_ans = (hints.get(q, {}).get("final_answer") or "").strip()
                if fallback_ans:
                    true_ans = fallback_ans

            top = topics.get(q, {})
            cls_val = top.get("classification")
            subs_val = json.dumps(top.get("subtopics") or [])
            init_h = top.get("initial_hardness")

            if q in existing_by_q:
                pid = existing_by_q[q]
                conn.execute(
                    sqlalchemy.text("""
                        UPDATE problems
                        SET question_ref = COALESCE(:q_ref, question_ref),
                            answer_ref = COALESCE(:a_ref, answer_ref),
                            true_answer = COALESCE(:true_ans, true_answer),
                            classification = COALESCE(:cls, classification),
                            subtopics = :subs,
                            initial_hardness = COALESCE(:init_h, initial_hardness),
                            hardness = COALESCE(:init_h, hardness)
                        WHERE id = :pid
                    """),
                    {
                        "q_ref": q_ref, "a_ref": a_ref, "true_ans": true_ans,
                        "cls": cls_val, "subs": subs_val, "init_h": init_h, "pid": pid,
                    },
                )
            else:
                res = conn.execute(
                    sqlalchemy.text("""
                        INSERT INTO problems
                            (year, level, format, question_number, question_ref, answer_ref, true_answer,
                             classification, subtopics, initial_hardness, hardness)
                        VALUES
                            (:year, :level, :fmt, :qnum, :q_ref, :a_ref, :true_ans, :cls, :subs, :init_h, :init_h)
                    """),
                    {
                        "year": year, "level": level, "fmt": fmt, "qnum": q,
                        "q_ref": q_ref, "a_ref": a_ref, "true_ans": true_ans,
                        "cls": cls_val, "subs": subs_val, "init_h": init_h,
                    },
                )
                pid = int(res.lastrowid)

            # problem_topics (primary + secondary)
            subs = top.get("subtopics") or []
            if subs:
                conn.execute(sqlalchemy.text("DELETE FROM problem_topics WHERE problem_id = :pid"), {"pid": pid})
                for idx, sid in enumerate(subs):
                    conn.execute(
                        sqlalchemy.text(
                            "INSERT INTO problem_topics (problem_id, topic_id, is_primary) VALUES (:pid, :tid, :prim)"
                        ),
                        {"pid": pid, "tid": sid, "prim": (idx == 0)},
                    )

            # problem_ai_metadata
            t_rec = texts.get(q, {})
            if t_rec:
                conn.execute(
                    sqlalchemy.text("""
                        INSERT INTO problem_ai_metadata
                            (problem_id, problem_text, has_essential_figure, figure_description, confidence, model, notes)
                        VALUES (:pid, :pt, :hef, :fd, :conf, :model, :notes)
                        ON DUPLICATE KEY UPDATE
                            problem_text = VALUES(problem_text),
                            has_essential_figure = VALUES(has_essential_figure),
                            figure_description = VALUES(figure_description),
                            confidence = VALUES(confidence),
                            model = VALUES(model),
                            notes = VALUES(notes)
                    """),
                    {
                        "pid": pid,
                        "pt": t_rec.get("problem_text", ""),
                        "hef": bool(t_rec.get("has_essential_figure", False)),
                        "fd": t_rec.get("figure_description", ""),
                        "conf": t_rec.get("confidence", "medium"),
                        "model": model,
                        "notes": t_rec.get("notes", ""),
                    },
                )

            # problem_contributions (hint & solution)
            h_rec = hints.get(q, {})
            for ctype in ("hint", "solution"):
                content = (h_rec.get(ctype) or "").strip()
                if not content:
                    continue
                conn.execute(
                    sqlalchemy.text(
                        "DELETE FROM problem_contributions WHERE problem_id = :pid AND username = :u AND contribution_type = :t"
                    ),
                    {"pid": pid, "u": DEFAULT_AI_USERNAME, "t": ctype},
                )
                conn.execute(
                    sqlalchemy.text(
                        "INSERT INTO problem_contributions (problem_id, username, contribution_type, content, points_awarded) "
                        "VALUES (:pid, :u, :t, :c, 0)"
                    ),
                    {"pid": pid, "u": DEFAULT_AI_USERNAME, "t": ctype, "c": content},
                )

        print(f"Committed {len(all_qnums)} problems for {year} {level} {fmt} to S3 & MySQL.")


# ---------------------------------------------------------------------------
# Main entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Unified PDF-to-MathArena test ingestion tool.")
    parser.add_argument("pdf_path", help="Path to the test PDF (or an existing staging directory to resume/commit)")
    parser.add_argument("--type", dest="test_type", help="Test type (mathcounts, aime, amc, vamo, mock, or custom)")
    parser.add_argument("--answer-pdf", help="Optional separate answer key PDF")
    parser.add_argument("--answers-in-same-pdf", action="store_true", help="Also scan this PDF for answers")
    parser.add_argument("--solutions-pdf", help="Optional separate solutions PDF")
    parser.add_argument("--solutions-in-same-pdf", action="store_true", help="Also scan this PDF for worked solutions")
    parser.add_argument("--problem-pages", help="1-indexed pages containing problems (e.g. '2-5' or '1,3,5-7')")
    parser.add_argument("--answer-pages", help="1-indexed pages containing answers (e.g. '8' or '6-7')")
    parser.add_argument("--solution-pages", help="1-indexed pages containing worked solutions (e.g. '9-14')")
    parser.add_argument("--pick-pages", action="store_true", help="Open visual browser page picker for selecting problem/answer/solution pages")
    parser.add_argument("--year", help="Test year (e.g. 2025)")
    parser.add_argument("--level", help="Test level/division (e.g. state, amc10, aime)")
    parser.add_argument("--format", help="Test format (e.g. sprint, amc, aime)")
    parser.add_argument("--stage-dir", help="Override staging directory")
    parser.add_argument(
        "--backend",
        choices=["api", "agy"],
        default="api",
        help="Model backend: 'api' (GEMINI_API_KEY, default) or 'agy' (headless Antigravity CLI / AI credits)",
    )
    parser.add_argument("--agy-lite-model", default="gemini-4-hydrogen-low", help="agy model for box detection, OCR, tagging, and solution extraction")
    parser.add_argument("--agy-model", default="gemini-helium-medium", help="agy model for hint/solution generation")
    parser.add_argument("--lite-model", default=DEFAULT_LITE_MODEL, help="Gemini API model for box detection, text OCR, and batched tagging")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Gemini API model for hint/solution generation")
    parser.add_argument("--dpi", type=int, default=200, help="Render DPI for saved page/crop PNGs")
    parser.add_argument("--detect-dpi", type=int, default=140, help="Lower DPI sent to Gemini Vision for box detection")
    parser.add_argument("--batch-size", type=int, default=10, help="Problems per topic+difficulty batch call")
    parser.add_argument("--detect-batch-size", type=int, default=5, help="PDF pages per box-detection batch call (agy backend)")
    parser.add_argument("--ocr-batch-size", type=int, default=5, help="Problem crops per OCR batch call (agy backend)")
    parser.add_argument("--hint-batch-size", type=int, default=9, help="Problems per hint+solution batch call (agy backend)")
    parser.add_argument("--pad-px", type=int, default=8)
    parser.add_argument("--skip-review", action="store_true", help="Skip launching review_boxes.py browser UI")
    parser.add_argument("--skip-hints", action="store_true", help="Skip hint/solution generation")
    parser.add_argument(
        "--solution-mode",
        choices=["rewrite", "generate", "copy"],
        default="rewrite",
        help="How to handle solutions: 'rewrite' (original AI rewrite using PDF solution for accuracy, default), 'generate' (from scratch), or 'copy' (verbatim from PDF)",
    )
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing DB/S3 records")
    parser.add_argument("--commit", action="store_true", help="Upload to S3 and write to MySQL (default is dry-run)")
    args = parser.parse_args()

    input_path = Path(args.pdf_path).expanduser().resolve()
    types = load_test_types()

    if input_path.is_dir() and (input_path / "manifest.json").exists():
        stage_dir = input_path
        manifest_path = stage_dir / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        type_key = manifest.get("test_type", "mock")
        profile = types.get(type_key, {"display_name": type_key, "difficulty_model": "ai_estimate"})
        year = str(manifest["year"])
        level = str(manifest.get("level", ""))
        fmt = str(manifest["format"])
        pdf_path = Path(manifest.get("problem_pdf") or "")
        answer_pdf = Path(manifest["answer_pdf"]) if manifest.get("answer_pdf") else None
        same_pdf_answers = bool(answer_pdf and str(answer_pdf) == str(pdf_path))
        solutions_pdf = Path(args.solutions_pdf).expanduser().resolve() if args.solutions_pdf else None
        same_pdf_solutions = bool(args.solutions_in_same_pdf) or (stage_dir / "extracted_solutions.json").exists()
        problem_pages = (
            parse_page_spec(args.problem_pages)
            if args.problem_pages is not None
            else manifest.get("problem_pages")
        )
        answer_pages = (
            parse_page_spec(args.answer_pages)
            if args.answer_pages is not None
            else manifest.get("answer_pages")
        )
        solution_pages = (
            parse_page_spec(args.solution_pages)
            if args.solution_pages is not None
            else manifest.get("solution_pages")
        )
        pages_dir = stage_dir / "pages"
        crops_dir = stage_dir / "crops"
        pages_dir.mkdir(parents=True, exist_ok=True)
        crops_dir.mkdir(parents=True, exist_ok=True)
    else:
        pdf_path = input_path
        type_key, profile = select_or_create_test_type(args.test_type, types)
        (
            year,
            level,
            fmt,
            answer_pdf,
            same_pdf_answers,
            solutions_pdf,
            same_pdf_solutions,
            problem_pages,
            answer_pages,
            solution_pages,
        ) = prompt_test_metadata(args, pdf_path, type_key, profile)

        slug_parts = [p for p in (year, _slugify(level) if level else "", _slugify(fmt)) if p]
        stage_dir = (
            Path(args.stage_dir).resolve()
            if args.stage_dir
            else REPO_ROOT / "staging" / "_".join(slug_parts)
        )
        pages_dir = stage_dir / "pages"
        crops_dir = stage_dir / "crops"
        pages_dir.mkdir(parents=True, exist_ok=True)
        crops_dir.mkdir(parents=True, exist_ok=True)
        manifest_path = stage_dir / "manifest.json"
        if not manifest_path.exists() and not pdf_path.exists():
            raise SystemExit(f"PDF not found: {pdf_path}")

    _cached_key: Optional[str] = None
    backend = args.backend
    lite_model = args.agy_lite_model if backend == "agy" else args.lite_model
    main_model = args.agy_model if backend == "agy" else args.model

    def get_api_key() -> str:
        nonlocal _cached_key
        if backend == "agy":
            return ""
        if _cached_key is None:
            import detect_boxes
            _cached_key = detect_boxes.load_gemini_api_key()
        return _cached_key

    vision_instructions = profile.get("vision_instructions", "")

    # Step 1: Box & answer detection (resumes if manifest.json already exists)
    if manifest_path.exists():
        print(f"\n[1/5] Resuming existing manifest at {manifest_path}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        print(f"\n[1/5] Detecting bounding boxes for {pdf_path.name} ({profile['display_name']}, backend={backend})...")
        all_pages, totals = detect_boxes_for_pdf(
            pdf_path, "problem", fmt, vision_instructions, pages_dir, get_api_key(),
            lite_model, args.dpi, args.pad_px, detect_dpi=args.detect_dpi,
            pages=problem_pages,
            backend=backend,
            detect_batch_size=args.detect_batch_size,
        )
        if answer_pdf:
            ans_pages, _ = detect_boxes_for_pdf(
                answer_pdf, "answer", fmt, vision_instructions, pages_dir, get_api_key(),
                lite_model, args.dpi, args.pad_px, detect_dpi=args.detect_dpi,
                pages=answer_pages,
                backend=backend,
                detect_batch_size=args.detect_batch_size,
            )
            all_pages.extend(ans_pages)
        elif same_pdf_answers:
            ans_pages, _ = detect_boxes_for_pdf(
                pdf_path, "answer", fmt, vision_instructions, pages_dir, get_api_key(),
                lite_model, args.dpi, args.pad_px, detect_dpi=args.detect_dpi,
                pages=answer_pages,
                backend=backend,
                detect_batch_size=args.detect_batch_size,
            )
            all_pages.extend(ans_pages)

        manifest = {
            "test_type": type_key,
            "year": year,
            "level": level,
            "format": fmt,
            "dpi": args.dpi,
            "pad_px": args.pad_px,
            "model": main_model,
            "backend": backend,
            "problem_pdf": str(pdf_path),
            "answer_pdf": str(answer_pdf) if answer_pdf else (str(pdf_path) if same_pdf_answers else None),
            "problem_pages": problem_pages,
            "answer_pages": answer_pages,
            "solution_pages": solution_pages,
            "pages": all_pages,
            "usage": totals,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Step 2: Optional browser review
    if not args.skip_review:
        print(f"\n[2/5] Launching box review UI for {stage_dir.name} (press Ctrl+C in terminal when done)...")
        try:
            subprocess.run([sys.executable, str(REPO_ROOT / "review_boxes.py"), str(stage_dir)], check=False)
        except KeyboardInterrupt:
            pass
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    problems, answers, warnings = publish_test.collect_items(manifest, stage_dir)
    csv_filled = 0
    for q in sorted(problems):
        if not (answers.get(q, {}).get("true_answer") or "").strip():
            csv_ans = lookup_amc_answer(year, level, fmt, q)
            if csv_ans:
                answers.setdefault(q, {})["true_answer"] = csv_ans
                csv_filled += 1
    if csv_filled:
        print(f"  Loaded {csv_filled} official answers from {AMC_ANSWERS_CSV_PATH.name}.")
    print(f"\nCollected {len(problems)} problems and {len(answers)} answers.")
    for w in warnings[:10]:
        print(f"  [warn] {w}")

    # Step 3: Problem text extraction
    print("\n[3/5] Extracting problem text...")
    text_cache = stage_dir / "problem_text.json"
    if text_cache.exists() and len(json.loads(text_cache.read_text(encoding="utf-8"))) >= len(problems):
        texts = {int(k): v for k, v in json.loads(text_cache.read_text(encoding="utf-8")).items()}
    else:
        texts = extract_texts_for_problems(
            problems,
            crops_dir,
            vision_instructions,
            bool(profile.get("is_multiple_choice", False)),
            get_api_key(),
            lite_model,
            text_cache,
            backend=backend,
            ocr_batch_size=args.ocr_batch_size,
        )

    # Step 4: Tags, primary/secondary leaves, and difficulty rating (batched)
    print("\n[4/5] Assigning tags, primary/secondary leaves, and difficulty...")
    topics_cache = stage_dir / "topics_and_difficulty.json"
    if topics_cache.exists() and len(json.loads(topics_cache.read_text(encoding="utf-8"))) >= len(problems):
        topics = {int(k): v for k, v in json.loads(topics_cache.read_text(encoding="utf-8")).items()}
    else:
        topics = assign_topics_and_difficulty(
            problems,
            texts,
            profile,
            level,
            fmt,
            get_api_key(),
            lite_model,
            topics_cache,
            batch_size=args.batch_size,
            backend=backend,
            year=year,
        )

    # Step 5: Hints & solutions (preferring extracted PDF solutions when available)
    extracted_solutions: Dict[int, Dict[str, str]] = {}
    sol_cache = stage_dir / "extracted_solutions.json"
    sol_source_pdf = solutions_pdf or (pdf_path if same_pdf_solutions else None)
    if sol_cache.exists():
        extracted_solutions = {int(k): v for k, v in json.loads(sol_cache.read_text(encoding="utf-8")).items()}
    elif sol_source_pdf is not None:
        print(f"\n[5/5] Extracting solutions from {sol_source_pdf.name}...")
        extracted_solutions = extract_solutions_from_pdf(
            sol_source_pdf,
            vision_instructions,
            get_api_key(),
            lite_model,
            args.detect_dpi,
            sol_cache,
            pages=solution_pages,
            backend=backend,
        )

    hints: Dict[int, Dict[str, Any]] = {}
    hints_cache = stage_dir / "hints_solutions.json"
    if hints_cache.exists() and len(json.loads(hints_cache.read_text(encoding="utf-8"))) >= len(problems):
        hints = {int(k): v for k, v in json.loads(hints_cache.read_text(encoding="utf-8")).items()}
    elif not args.skip_hints or extracted_solutions:
        print(f"\n[5/5] Preparing hints and step-by-step solutions (mode={args.solution_mode})...")
        hints = generate_hints_for_problems(
            problems,
            answers,
            texts,
            get_api_key(),
            main_model,
            hints_cache,
            extracted_solutions=extracted_solutions,
            backend=backend,
            solution_mode=args.solution_mode,
            is_mc=bool(profile.get("is_multiple_choice", False)),
            hint_batch_size=args.hint_batch_size,
        )

    review_html = stage_dir / "review_summary.html"
    write_review_html(review_html, year, level, fmt, problems, answers, texts, topics, hints)
    print(f"\nWrote visual review summary to {review_html}")

    if not args.commit:
        rel_stage = stage_dir
        try:
            rel_stage = stage_dir.relative_to(REPO_ROOT)
        except ValueError:
            pass

        print("\nDRY-RUN complete. Inspect review_summary.html, then run:")
        print(f"\n  # 1) Commit locally:")
        print(f"  .venv/bin/python ingest_test.py {rel_stage} --skip-review --commit")
        print(f"\n  # 2) Copy staging to production:")
        print(f"  scp -r {rel_stage} ec2:~/MathArena/staging/")
        print(f"\n  # 3) SSH to production and commit there (no API key needed):")
        print(f"  ssh ec2")
        print(f"  cd MathArena")
        print(f"  .venv/bin/python ingest_test.py {rel_stage} --skip-review --commit")
        return

    print("\nCommitting to S3 & MySQL...")
    commit_to_s3_and_db(
        year, level, fmt, problems, answers, texts, topics, hints, main_model, args.overwrite
    )


if __name__ == "__main__":
    main()
