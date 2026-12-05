# Adding New MATHCOUNTS Tests to MathArena

Standalone local pipeline to find missing tests, auto-detect problem/answer bounding boxes with Gemini Vision, review/adjust them in a local browser UI, and upload crops + metadata to S3 and MySQL.

---

## Prerequisites

- Python virtual environment (`.venv/`) with `pymupdf`, `pillow`, `boto3`, `flask`, `sqlalchemy`, `pymysql`, `requests`, `pyyaml`
- `.env` in the repo root containing:
  - `MATHARENA_DB_PASSWORD=...`
  - `GEMINI_API_KEY=...`
- AWS credentials configured for `boto3` with write access to S3 bucket `math-arena-bucket`

---

## Step 0: Find Missing Tests (`audit_missing_tests.py`)

Scans `/home/packj/doc/mathcounts/pdfs/tests` and compares against the `problems` table in MySQL (read-only).

```bash
.venv/bin/python audit_missing_tests.py
```

Optional flags:
- `--pdf-root /path/to/pdfs` — override default PDF directory
- `--include-countdown` — include `countdown/` PDFs in the report

---

## Step 1: Auto-Detect Bounding Boxes (`detect_boxes.py`)

Renders PDF pages to PNG (default 200 DPI), skips obvious cover/other-round pages, calls `gemini-2.5-flash` to detect bounding boxes (and extract `true_answer` on answer pages), and saves everything to `staging/<year>_<level>_<format>/`.

```bash
.venv/bin/python detect_boxes.py \
  --problem-pdf "/home/packj/doc/mathcounts/pdfs/tests/sprint/2025 State Sprint.pdf" \
  --answer-pdf "/home/packj/doc/mathcounts/pdfs/tests/answers/2025 State Answers.pdf" \
  --year 2025 --level state --format sprint
```

If you only have the problem PDF (no answer PDF yet), omit `--answer-pdf`:

```bash
.venv/bin/python detect_boxes.py \
  --problem-pdf "/home/packj/doc/mathcounts/pdfs/tests/sprint/2026 COMPLETE State Sprint  - for website.pdf" \
  --year 2026 --level state --format sprint
```

Optional flags:
- `--dpi 200` — render resolution (higher = sharper crops, slightly more pixels)
- `--pad-px 8` — extra pixel padding around each detected box
- `--model gemini-2.5-flash` — Gemini model to use

---

## Step 2: Review & Adjust Boxes in Browser (`review_boxes.py`)

Launches a local web UI (default `http://127.0.0.1:5055`) to inspect pre-drawn boxes and live cropped previews.

```bash
.venv/bin/python review_boxes.py staging/2025_state_sprint
```

Optional flags:
- `--port 5055` — change local port

### Controls in the UI
- **Select a box:** Click inside a box or click its card in the right sidebar.
- **Resize:** Drag any of the 8 corner/edge handles on the selected box.
- **Move:** Drag inside the selected box.
- **Add a missed box:** Drag on empty space (or click **+ Draw Box** first if overlapping an existing box).
- **Delete a box:** Press `Delete` / `Backspace`, click **Delete Selected**, or click `×` on its card.
- **Edit `Q#` or `true_answer`:** Edit directly in the right sidebar card.
- **Approve & Advance:** Click **Approve & Next (Enter)** (or press `Enter`).
- All edits auto-save immediately to `staging/<test>/manifest.json`.

---

## Step 3: Validate, Upload to S3, & Insert into MySQL (`publish_test.py`)

Always run a **dry-run** first (the default, no S3 or DB writes):

```bash
.venv/bin/python publish_test.py staging/2025_state_sprint
```

Review the dry-run summary:
- Confirms paired problem/answer counts
- Checks `problems` in MySQL for existing `(year, level, format, question_number)` rows
- Warns if any non-empty page is unapproved or if any problem/answer numbers are unpaired

When ready, pass `--commit` to crop PNGs, upload to S3, and insert into MySQL:

```bash
.venv/bin/python publish_test.py staging/2025_state_sprint --commit
```

Optional flags:
- `--allow-partial` — allow publishing problems that do not have a matching answer yet (or vice versa)
- `--overwrite` — update existing DB rows and overwrite S3 objects for matching `(year, level, format, question_number)`

---

## S3 & Database Naming Conventions

For each problem `qnum` in `(year, level, format)`:
- **S3 Question key:** `Questions/{format}_{year}_{level}_Question{qnum:04d}.png`
  - **DB `question_ref`:** `cards/{format}_{year}_{level}_Question{qnum:04d}.png`
- **S3 Answer key:** `Answers/Answer_{year}_{level}_{format}_{qnum}.png`
  - **DB `answer_ref`:** `Answers/Answer_{year}_{level}_{format}_{qnum}.png`
- **DB `true_answer`:** populated from the extracted/reviewed answer text when available.
