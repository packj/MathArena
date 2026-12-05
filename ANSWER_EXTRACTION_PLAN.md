# Answer Text Extraction Plan (Offline / Standalone)

## Goal
Extract `true_answer` text from existing answer images (`problems.answer_ref` in S3) for problems that currently have no `true_answer` in the database, using a standalone offline script. **No database writes** will happen until accuracy is benchmarked and verified.

---

## Existing Codebase Context
- **Database (`problems` table, via `db_aws.py`):**
  - `id`: problem primary key
  - `answer_ref`: S3 key for the answer image (e.g., `Answers/...`)
  - `true_answer`: canonical answer text (currently missing/empty on some rows)
  - `accepted_answers`: JSON list (or string) of alternative accepted answers
- **S3 Access:** `boto3` (`requirements.txt` / `db_aws.py`)
- **Answer Matching (`utils.py`):**
  - `check_answer_match(user_answer, accepted_answers_json, true_answer)`
  - `is_unambiguous_math_answer(ans)` — returns `True` for integers, decimals, and simple fractions `a/b` (stripping `$`, `%`, commas, whitespace). Expressions like `3*sqrt(2)`, `9pi`, tuples, etc. return `False` and fall back to self-grading if not auto-matched.

---

## Approach: Vision LLM (Not Traditional OCR)
Traditional OCR (e.g., Tesseract) struggles with stacked fractions, radicals, exponents, `pi`, and multi-line solution images where the final answer must be distinguished from intermediate steps. A vision-capable LLM (e.g., Gemini, GPT-4o, or Claude) can read math notation and return structured JSON.

---

## Phased Plan

### Phase 1: Benchmark on Already-Labeled Problems
1. Query ~50–100 problems from `problems` where `answer_ref IS NOT NULL` and `true_answer IS NOT NULL AND TRIM(true_answer) != ''`.
2. Download each answer image from S3.
3. Run the vision model with a structured JSON prompt returning:
   - `answer`: normalized final answer string
   - `confidence`: `"high" | "medium" | "low"`
   - `notes`: brief note (e.g., units stripped, multi-part, solution vs. answer-only, illegible)
4. Compare each extracted `answer` against the existing `true_answer` using `utils.check_answer_match(...)`.
5. Output a benchmark report (accuracy %, breakdown by confidence, and all mismatches) to refine the prompt before touching unlabeled problems.

### Phase 2: Dry-Run Extraction on Missing Answers
1. Query `problems` where `answer_ref IS NOT NULL` and `(true_answer IS NULL OR TRIM(true_answer) = '')`.
2. Run the tuned extraction script in batches (with rate-limit handling and resume support via a JSONL checkpoint file).
3. Write outputs locally (no DB changes):
   - `extracted_answers.jsonl` / `extracted_answers.csv` (`problem_id`, `answer_ref`, `extracted_answer`, `confidence`, `is_unambiguous`, `notes`)
   - `review.html`: a static HTML page displaying each answer image side-by-side with the extracted text and confidence for quick human spot-checking.

### Phase 3: Review & Apply to Database (Separate Script)
1. Manually review `review.html` / `extracted_answers.csv` (focusing on `medium`/`low` confidence rows and any unusual formats).
2. Run a separate `apply_extracted_answers.py` script (with `--dry-run` default and explicit `--commit` flag) that updates `problems.true_answer` only for approved/verified rows where `true_answer` is still empty.

---

## Prompting & Formatting Guidelines
- Strip trailing units (e.g., `cm`, `sq in`, `degrees`) when the answer is numeric, or note them in `notes` / `accepted_answers`.
- Format fractions as `a/b`, radicals as `sqrt(...)`, and `pi` as `pi` (matching `utils.normalize_math_answer`).
- Never guess when an image is cropped, blank, or illegible—return `answer: ""` and `confidence: "low"`.
