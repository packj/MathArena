#!/usr/bin/env python3
"""
Standalone local browser UI to visually browse PDF pages and select page ranges
for Problems, Answers, and Solutions.

Usage:
  .venv/bin/python select_pages.py path/to/test.pdf
  .venv/bin/python select_pages.py path/to/test.pdf --modes problem answer
"""

from __future__ import annotations

import argparse
import json
import os
import threading
import webbrowser
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import fitz  # PyMuPDF
from flask import Flask, Response, jsonify, render_template_string, request

HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Select Pages — {{ title }}</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: system-ui, -apple-system, sans-serif;
    background: #181a1f;
    color: #e6e8ec;
    height: 100vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 16px;
    background: #22252c;
    border-bottom: 1px solid #333844;
    flex-wrap: wrap;
  }
  header h1 { font-size: 16px; margin: 0; font-weight: 600; }
  .spacer { flex: 1; }
  .badges { display: flex; gap: 6px; align-items: center; }
  .badge {
    font-size: 12px;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 999px;
    opacity: 0.25;
    border: 1px solid transparent;
  }
  .badge.on { opacity: 1; }
  .badge.problem { background: rgba(59,130,246,0.2); color: #93c5fd; border-color: #3b82f6; }
  .badge.answer  { background: rgba(16,185,129,0.2); color: #6ee7b7; border-color: #10b981; }
  .badge.solution{ background: rgba(245,158,11,0.2); color: #fcd34d; border-color: #f59e0b; }

  button {
    font: inherit;
    padding: 8px 12px;
    border-radius: 6px;
    border: 1px solid #444b5a;
    background: #2d323d;
    color: #e6e8ec;
    cursor: pointer;
    transition: background 0.12s, border-color 0.12s;
  }
  button:hover:not(:disabled) { background: #39404f; }
  button:disabled { opacity: 0.4; cursor: not-allowed; }
  button.primary { background: #2563eb; border-color: #2563eb; color: #fff; font-weight: 600; }
  button.primary:hover:not(:disabled) { background: #1d4ed8; }
  button.btn-problem { border-color: #3b82f6; }
  button.btn-problem.is-set { background: rgba(59,130,246,0.22); }
  button.btn-answer  { border-color: #10b981; }
  button.btn-answer.is-set { background: rgba(16,185,129,0.22); }
  button.btn-solution{ border-color: #f59e0b; }
  button.btn-solution.is-set { background: rgba(245,158,11,0.22); }
  button.clear-btn { padding: 2px 8px; font-size: 12px; color: #9ca3af; }

  main { flex: 1; display: flex; overflow: hidden; }
  #viewer-area {
    flex: 1;
    display: flex;
    flex-direction: column;
    background: #111317;
    overflow: hidden;
  }
  #viewer-row {
    flex: 1;
    display: flex;
    overflow: hidden;
    position: relative;
  }
  #img-wrap {
    flex: 1;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 16px;
    overflow: hidden;
  }
  #page-img {
    max-width: 100%;
    max-height: 100%;
    background: #fff;
    box-shadow: 0 4px 24px rgba(0,0,0,0.6);
    user-select: none;
    border-radius: 2px;
  }
  #vscroll-wrap {
    width: 34px;
    background: #1a1d24;
    border-left: 1px solid #2b303a;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 12px 0;
    gap: 6px;
  }
  #page-slider-v {
    writing-mode: vertical-lr;
    direction: ltr;
    flex: 1;
    width: 18px;
    cursor: pointer;
    accent-color: #3b82f6;
  }
  #bottom-bar {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 16px;
    background: #1c1f26;
    border-top: 1px solid #333844;
  }
  #page-slider-h {
    flex: 1;
    cursor: pointer;
    accent-color: #3b82f6;
  }
  #page-label {
    font-size: 13px;
    font-variant-numeric: tabular-nums;
    min-width: 100px;
    text-align: center;
  }

  #sidebar {
    width: 340px;
    border-left: 1px solid #333844;
    background: #22252c;
    display: flex;
    flex-direction: column;
    padding: 14px;
    gap: 14px;
    overflow-y: auto;
  }
  .section-card {
    background: #181a1f;
    border: 1px solid #333844;
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .section-card.problem { border-left: 4px solid #3b82f6; }
  .section-card.answer  { border-left: 4px solid #10b981; }
  .section-card.solution{ border-left: 4px solid #f59e0b; }
  .section-card.disabled { opacity: 0.4; }
  .section-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 13px;
    font-weight: 600;
  }
  .section-range {
    font-size: 12px;
    color: #9ca3af;
    font-variant-numeric: tabular-nums;
  }
  .btn-pair {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }
  .hint {
    font-size: 12px;
    color: #9ca3af;
    line-height: 1.45;
  }
  #done-screen {
    display: none;
    position: fixed;
    inset: 0;
    background: #181a1f;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    gap: 10px;
    z-index: 100;
    text-align: center;
  }
  #done-screen h2 { margin: 0; }
</style>
</head>
<body>
<header>
  <h1>{{ title }}</h1>
  <div class="badges">
    <span id="badge-problem" class="badge problem">Problem</span>
    <span id="badge-answer" class="badge answer">Answer</span>
    <span id="badge-solution" class="badge solution">Solution</span>
  </div>
  <span class="spacer"></span>
  <button id="cancel-btn">Cancel</button>
  <button id="done-btn" class="primary">Done &amp; Continue</button>
</header>

<main>
  <div id="viewer-area">
    <div id="viewer-row">
      <div id="img-wrap">
        <img id="page-img" alt="PDF Page" />
      </div>
      <div id="vscroll-wrap" title="Scroll to flip through pages">
        <span style="font-size:11px;color:#9ca3af;">1</span>
        <input id="page-slider-v" type="range" min="1" max="{{ page_count }}" value="1" />
        <span style="font-size:11px;color:#9ca3af;">{{ page_count }}</span>
      </div>
    </div>
    <div id="bottom-bar">
      <button id="prev-btn">&larr; Prev</button>
      <input id="page-slider-h" type="range" min="1" max="{{ page_count }}" value="1" />
      <span id="page-label">Page 1 / {{ page_count }}</span>
      <button id="next-btn">Next &rarr;</button>
    </div>
  </div>

  <aside id="sidebar">
    <div class="section-card problem" id="card-problem">
      <div class="section-head">
        <span>Problems</span>
        <button class="clear-btn" data-clear="problem">Clear</button>
      </div>
      <div class="section-range" id="range-problem">Not set</div>
      <div class="btn-pair">
        <button id="btn-first-problem" class="btn-problem">First Problem</button>
        <button id="btn-last-problem" class="btn-problem">Last Problem</button>
      </div>
    </div>

    <div class="section-card answer" id="card-answer">
      <div class="section-head">
        <span>Answers</span>
        <button class="clear-btn" data-clear="answer">Clear</button>
      </div>
      <div class="section-range" id="range-answer">Not set</div>
      <div class="btn-pair">
        <button id="btn-first-answer" class="btn-answer">First Answer</button>
        <button id="btn-last-answer" class="btn-answer">Last Answer</button>
      </div>
    </div>

    <div class="section-card solution" id="card-solution">
      <div class="section-head">
        <span>Solutions</span>
        <button class="clear-btn" data-clear="solution">Clear</button>
      </div>
      <div class="section-range" id="range-solution">Not set</div>
      <div class="btn-pair">
        <button id="btn-first-solution" class="btn-solution">First Solution</button>
        <button id="btn-last-solution" class="btn-solution">Last Solution</button>
      </div>
    </div>

    <div class="hint">
      &bull; Scroll mousewheel on the page or drag the scrollbar to flip pages.<br>
      &bull; Arrow keys / PageUp / PageDown also navigate.<br>
      &bull; Clicking <strong>First</strong> before <strong>Last</strong> automatically sets <strong>Last</strong> to the same page (great for single-page answer keys).<br>
      &bull; Click <strong>Done &amp; Continue</strong> when finished.
    </div>
  </aside>
</main>

<div id="done-screen">
  <h2 id="done-title">Selection saved!</h2>
  <p id="done-summary" style="color:#9ca3af;margin:0;"></p>
  <p style="color:#9ca3af;font-size:13px;">You can close this tab and return to the terminal.</p>
</div>

<script>
const PAGE_COUNT = {{ page_count }};
const ENABLED = new Set({{ modes_json|safe }});
let currentPage = 1;

const sel = {{ initial_json|safe }};
// sel = { problem: {first: null, last: null}, answer: {...}, solution: {...} }

const pageImg = document.getElementById('page-img');
const pageLabel = document.getElementById('page-label');
const sliderV = document.getElementById('page-slider-v');
const sliderH = document.getElementById('page-slider-h');
const prevBtn = document.getElementById('prev-btn');
const nextBtn = document.getElementById('next-btn');

const prefetchCache = new Set();
function prefetchPage(p) {
  if (p < 1 || p > PAGE_COUNT || prefetchCache.has(p)) return;
  prefetchCache.add(p);
  const im = new Image();
  im.src = `/page/${p}.png`;
}

function showPage(p) {
  p = Math.max(1, Math.min(PAGE_COUNT, p));
  currentPage = p;
  pageImg.src = `/page/${p}.png`;
  pageLabel.textContent = `Page ${p} / ${PAGE_COUNT}`;
  sliderV.value = String(p);
  sliderH.value = String(p);
  prevBtn.disabled = (p <= 1);
  nextBtn.disabled = (p >= PAGE_COUNT);
  updateBadges();
  prefetchPage(p + 1);
  prefetchPage(p - 1);
}

function inRange(kind, p) {
  const r = sel[kind];
  return r && r.first !== null && r.last !== null && p >= r.first && p <= r.last;
}

function updateBadges() {
  for (const kind of ['problem', 'answer', 'solution']) {
    const b = document.getElementById(`badge-${kind}`);
    b.classList.toggle('on', inRange(kind, currentPage));
  }
}

function formatRange(kind) {
  const r = sel[kind];
  if (!ENABLED.has(kind)) return 'Not applicable for this PDF';
  if (!r || r.first === null) return 'Not set';
  if (r.last === null || r.first === r.last) return `Page ${r.first}`;
  return `Pages ${r.first}–${r.last} (${r.last - r.first + 1} pages)`;
}

function renderSidebar() {
  for (const kind of ['problem', 'answer', 'solution']) {
    const enabled = ENABLED.has(kind);
    const card = document.getElementById(`card-${kind}`);
    card.classList.toggle('disabled', !enabled);
    const r = sel[kind];
    document.getElementById(`range-${kind}`).textContent = formatRange(kind);
    const bf = document.getElementById(`btn-first-${kind}`);
    const bl = document.getElementById(`btn-last-${kind}`);
    const clr = card.querySelector('.clear-btn');
    bf.disabled = !enabled;
    bl.disabled = !enabled;
    clr.disabled = !enabled;
    bf.textContent = (r && r.first !== null) ? `First: p${r.first}` : `First ${kind[0].toUpperCase() + kind.slice(1)}`;
    bl.textContent = (r && r.last !== null) ? `Last: p${r.last}` : `Last ${kind[0].toUpperCase() + kind.slice(1)}`;
    bf.classList.toggle('is-set', !!(r && r.first !== null));
    bl.classList.toggle('is-set', !!(r && r.last !== null));
  }
  updateBadges();
}

function setFirst(kind) {
  const r = sel[kind];
  r.first = currentPage;
  if (r.last === null || r.last < currentPage) {
    r.last = currentPage;
  }
  renderSidebar();
}

function setLast(kind) {
  const r = sel[kind];
  r.last = currentPage;
  if (r.first === null || r.first > currentPage) {
    r.first = currentPage;
  }
  renderSidebar();
}

for (const kind of ['problem', 'answer', 'solution']) {
  document.getElementById(`btn-first-${kind}`).addEventListener('click', () => setFirst(kind));
  document.getElementById(`btn-last-${kind}`).addEventListener('click', () => setLast(kind));
}
document.querySelectorAll('.clear-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const kind = btn.dataset.clear;
    sel[kind] = { first: null, last: null };
    renderSidebar();
  });
});

prevBtn.addEventListener('click', () => showPage(currentPage - 1));
nextBtn.addEventListener('click', () => showPage(currentPage + 1));
sliderV.addEventListener('input', () => showPage(parseInt(sliderV.value, 10)));
sliderH.addEventListener('input', () => showPage(parseInt(sliderH.value, 10)));

let wheelAccum = 0;
let lastWheelTime = 0;
document.getElementById('viewer-area').addEventListener('wheel', (e) => {
  e.preventDefault();
  const now = Date.now();
  if (now - lastWheelTime > 200) wheelAccum = 0;
  lastWheelTime = now;
  wheelAccum += e.deltaY;
  if (Math.abs(wheelAccum) >= 35) {
    showPage(currentPage + (wheelAccum > 0 ? 1 : -1));
    wheelAccum = 0;
  }
}, { passive: false });

document.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT') return;
  if (e.key === 'ArrowRight' || e.key === 'ArrowDown' || e.key === 'PageDown' || e.key === ' ') {
    e.preventDefault();
    showPage(currentPage + 1);
  } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp' || e.key === 'PageUp') {
    e.preventDefault();
    showPage(currentPage - 1);
  }
});

document.getElementById('done-btn').addEventListener('click', async () => {
  const res = await fetch('/api/save', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ cancelled: false, selection: sel }),
  });
  const data = await res.json();
  document.getElementById('done-title').textContent = 'Selection saved!';
  document.getElementById('done-summary').textContent = data.summary || '';
  document.getElementById('done-screen').style.display = 'flex';
});

document.getElementById('cancel-btn').addEventListener('click', async () => {
  await fetch('/api/save', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ cancelled: true, selection: sel }),
  });
  document.getElementById('done-title').textContent = 'Cancelled';
  document.getElementById('done-summary').textContent = 'No page ranges were changed.';
  document.getElementById('done-screen').style.display = 'flex';
});

renderSidebar();
showPage(1);
</script>
</body>
</html>
"""


def _range_dict_to_pages(entry: Optional[Dict[str, Optional[int]]]) -> Optional[List[int]]:
    if not entry:
        return None
    first = entry.get("first")
    last = entry.get("last")
    if first is None and last is None:
        return None
    if first is None:
        first = last
    if last is None:
        last = first
    if first is None or last is None:
        return None
    lo, hi = min(int(first), int(last)), max(int(first), int(last))
    return list(range(lo, hi + 1))


def _pages_to_range_dict(pages: Optional[List[int]]) -> Dict[str, Optional[int]]:
    if not pages:
        return {"first": None, "last": None}
    return {"first": int(min(pages)), "last": int(max(pages))}


def _format_summary(pages_by_kind: Dict[str, Optional[List[int]]], modes: Sequence[str]) -> str:
    parts = []
    for kind in modes:
        plist = pages_by_kind.get(kind)
        if not plist:
            parts.append(f"{kind.title()}: not set")
        elif len(plist) == 1:
            parts.append(f"{kind.title()}: p{plist[0]}")
        else:
            parts.append(f"{kind.title()}: p{plist[0]}-{plist[-1]}")
    return " | ".join(parts)


def create_app(
    pdf_path: Path,
    modes: Sequence[str] = ("problem", "answer", "solution"),
    initial: Optional[Dict[str, Optional[List[int]]]] = None,
    dpi: int = 130,
    on_done=None,
) -> Flask:
    """Create the Flask app for the visual page picker."""
    pdf_path = Path(pdf_path).resolve()
    doc = fitz.open(str(pdf_path))
    page_count = len(doc)
    png_cache: Dict[int, bytes] = {}
    cache_lock = threading.Lock()
    initial = initial or {}

    initial_state = {
        kind: _pages_to_range_dict(initial.get(kind))
        for kind in ("problem", "answer", "solution")
    }

    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template_string(
            HTML_TEMPLATE,
            title=pdf_path.name,
            page_count=page_count,
            modes_json=json.dumps(list(modes)),
            initial_json=json.dumps(initial_state),
        )

    @app.get("/page/<int:page_num>.png")
    def get_page_png(page_num: int):
        if page_num < 1 or page_num > page_count:
            return ("Page out of range", 404)
        with cache_lock:
            img_bytes = png_cache.get(page_num)
            if img_bytes is None:
                pix = doc[page_num - 1].get_pixmap(dpi=dpi)
                img_bytes = pix.tobytes("png")
                png_cache[page_num] = img_bytes
        return Response(img_bytes, mimetype="image/png")

    @app.post("/api/save")
    def save_selection():
        data = request.get_json(force=True) or {}
        cancelled = bool(data.get("cancelled", False))
        raw_sel = data.get("selection") or {}
        result: Dict[str, Optional[List[int]]] = {}
        for kind in modes:
            plist = _range_dict_to_pages(raw_sel.get(kind))
            if plist:
                plist = [p for p in plist if 1 <= p <= page_count]
            result[kind] = plist or None
        summary = _format_summary(result, modes)
        if on_done is not None:
            on_done(cancelled, result)
        return jsonify({"ok": True, "cancelled": cancelled, "selection": result, "summary": summary})

    return app


def pick_pages_for_pdf(
    pdf_path: Path,
    modes: Sequence[str] = ("problem", "answer", "solution"),
    initial: Optional[Dict[str, Optional[List[int]]]] = None,
    port: int = 5056,
    dpi: int = 130,
    open_browser: bool = True,
) -> Optional[Dict[str, Optional[List[int]]]]:
    """Launch the local browser UI, block until the user clicks Done/Cancel, and return selected pages."""
    from werkzeug.serving import make_server

    outcome: Dict[str, object] = {"cancelled": True, "result": None}
    server_holder: List[object] = []

    def _on_done(cancelled: bool, result: Dict[str, Optional[List[int]]]):
        outcome["cancelled"] = cancelled
        outcome["result"] = result
        if server_holder:
            threading.Thread(target=server_holder[0].shutdown, daemon=True).start()

    app = create_app(pdf_path, modes=modes, initial=initial, dpi=dpi, on_done=_on_done)
    server = make_server("127.0.0.1", port, app, threaded=True)
    server_holder.append(server)

    url = f"http://127.0.0.1:{port}/"
    print(f"Opening page picker for {Path(pdf_path).name} ({', '.join(modes)}) at {url}")
    print("Click 'Done & Continue' in the browser when finished (or press Ctrl+C to cancel).")
    if open_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nPage picker cancelled.")
        return None
    finally:
        server.server_close()

    if outcome["cancelled"]:
        return None
    return outcome["result"]  # type: ignore[return-value]


def main() -> None:
    parser = argparse.ArgumentParser(description="Visually select PDF page ranges for problems, answers, and solutions.")
    parser.add_argument("pdf_path", help="Path to the PDF file")
    parser.add_argument(
        "--modes",
        nargs="+",
        choices=["problem", "answer", "solution"],
        default=["problem", "answer", "solution"],
        help="Which page types to enable buttons for",
    )
    parser.add_argument("--port", type=int, default=5056)
    parser.add_argument("--dpi", type=int, default=130)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    pdf_path = Path(args.pdf_path).expanduser().resolve()
    if not pdf_path.exists():
        raise SystemExit(f"PDF not found: {pdf_path}")

    result = pick_pages_for_pdf(
        pdf_path,
        modes=args.modes,
        port=args.port,
        dpi=args.dpi,
        open_browser=not args.no_browser,
    )
    if result is None:
        print("Cancelled.")
    else:
        print("\nSelected pages:")
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
