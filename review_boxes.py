#!/usr/bin/env python3
"""
Phase 2: Standalone local browser UI to review and tweak detected bounding boxes
in a staging directory's manifest.json.

Usage:
  .venv/bin/python review_boxes.py staging/2025_state_sprint
  .venv/bin/python review_boxes.py staging/2025_state_sprint --port 5055
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from flask import Flask, jsonify, render_template_string, request, send_from_directory

HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Box Review — {{ title }}</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: #181a1f; color: #e6e8ec; height: 100vh; display: flex; flex-direction: column; }
  header { display: flex; align-items: center; gap: 12px; padding: 10px 16px; background: #22252c; border-bottom: 1px solid #333844; flex-wrap: wrap; }
  header h1 { font-size: 16px; margin: 0; font-weight: 600; }
  select, button, input { font: inherit; }
  button { padding: 6px 12px; border-radius: 6px; border: 1px solid #444b5a; background: #2d323d; color: #e6e8ec; cursor: pointer; }
  button:hover { background: #39404f; }
  button.primary { background: #2563eb; border-color: #2563eb; color: #fff; font-weight: 600; }
  button.primary:hover { background: #1d4ed8; }
  button.active { background: #059669; border-color: #059669; color: #fff; }
  button.danger { background: #991b1b; border-color: #991b1b; color: #fff; }
  select { padding: 5px 8px; border-radius: 6px; border: 1px solid #444b5a; background: #181a1f; color: #e6e8ec; }
  .spacer { flex: 1; }
  .status { font-size: 13px; color: #9ca3af; }
  main { flex: 1; display: flex; overflow: hidden; }
  #canvas-wrap { flex: 1; overflow: auto; display: flex; justify-content: center; align-items: flex-start; padding: 16px; background: #111317; }
  canvas#page-canvas { background: #fff; box-shadow: 0 4px 24px rgba(0,0,0,0.6); cursor: crosshair; }
  #sidebar { width: 380px; border-left: 1px solid #333844; background: #22252c; display: flex; flex-direction: column; overflow: hidden; }
  #sidebar-head { padding: 10px 14px; border-bottom: 1px solid #333844; font-size: 13px; color: #9ca3af; }
  #items-list { flex: 1; overflow-y: auto; padding: 10px; display: flex; flex-direction: column; gap: 10px; }
  .item-card { background: #181a1f; border: 1px solid #333844; border-radius: 8px; padding: 8px; cursor: pointer; }
  .item-card.selected { border-color: #3b82f6; box-shadow: 0 0 0 1px #3b82f6; }
  .item-row { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
  .item-row label { font-size: 12px; color: #9ca3af; }
  .item-row input[type=number] { width: 64px; padding: 3px 6px; background: #22252c; border: 1px solid #444b5a; color: #fff; border-radius: 4px; }
  .item-row input[type=text] { flex: 1; min-width: 0; padding: 3px 6px; background: #22252c; border: 1px solid #444b5a; color: #fff; border-radius: 4px; }
  .crop-preview { width: 100%; max-height: 150px; object-fit: contain; background: #fff; border-radius: 4px; display: block; }
  .hint { font-size: 12px; color: #9ca3af; padding: 8px 14px; border-top: 1px solid #333844; }
</style>
</head>
<body>
<header>
  <h1>{{ title }}</h1>
  <select id="page-select"></select>
  <button id="prev-btn">Prev</button>
  <button id="next-btn">Next</button>
  <button id="approve-btn" class="primary">Approve &amp; Next (Enter)</button>
  <button id="draw-mode-btn">+ Draw Box</button>
  <button id="delete-btn" class="danger">Delete Selected</button>
  <span class="spacer"></span>
  <span id="status" class="status">Loading...</span>
</header>
<main>
  <div id="canvas-wrap">
    <canvas id="page-canvas"></canvas>
  </div>
  <aside id="sidebar">
    <div id="sidebar-head">Detected Items (click box or card to select)</div>
    <div id="items-list"></div>
    <div class="hint">
      Drag corners/edges to resize &bull; Drag inside to move &bull; Drag on empty space (or + Draw Box) to add &bull; Delete key removes selected
    </div>
  </aside>
</main>

<script>
let manifest = null;
let pageIdx = 0;
let selectedIdx = -1;
let drawMode = false;
let pageImg = new Image();
let scale = 1.0;

const canvas = document.getElementById('page-canvas');
const ctx = canvas.getContext('2d');
const pageSelect = document.getElementById('page-select');
const itemsList = document.getElementById('items-list');
const statusEl = document.getElementById('status');
const drawBtn = document.getElementById('draw-mode-btn');

const HANDLE_SIZE = 8;
let dragState = null; // { mode: 'move'|'resize'|'draw', handle, startX, startY, origBox }

async function loadManifest() {
  const res = await fetch('/api/manifest');
  manifest = await res.json();
  // Start on first non-empty page if available
  const firstNonEmpty = manifest.pages.findIndex(p => p.items && p.items.length > 0);
  pageIdx = firstNonEmpty >= 0 ? firstNonEmpty : 0;
  rebuildPageSelect();
  loadPage(pageIdx);
}

function rebuildPageSelect() {
  pageSelect.innerHTML = '';
  manifest.pages.forEach((p, i) => {
    const opt = document.createElement('option');
    opt.value = i;
    const mark = p.approved ? '✓ ' : '';
    opt.textContent = `${mark}${p.kind} p${p.page_number} (${p.items.length} items)`;
    pageSelect.appendChild(opt);
  });
  pageSelect.value = pageIdx;
}

function loadPage(idx) {
  pageIdx = idx;
  selectedIdx = -1;
  pageSelect.value = idx;
  const page = manifest.pages[pageIdx];
  statusEl.textContent = `Page ${idx + 1}/${manifest.pages.length}` + (page.approved ? ' (Approved)' : '');
  pageImg = new Image();
  pageImg.onload = () => {
    const wrap = document.getElementById('canvas-wrap');
    const maxW = wrap.clientWidth - 32;
    scale = Math.min(1.0, maxW / pageImg.width);
    canvas.width = Math.round(pageImg.width * scale);
    canvas.height = Math.round(pageImg.height * scale);
    render();
    renderSidebar();
  };
  pageImg.src = '/staging/' + page.image_file;
}

function render() {
  const page = manifest.pages[pageIdx];
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(pageImg, 0, 0, canvas.width, canvas.height);

  page.items.forEach((item, i) => {
    const [x1, y1, x2, y2] = item.box_px.map(v => v * scale);
    const isSel = i === selectedIdx;
    ctx.strokeStyle = isSel ? '#2563eb' : (page.kind === 'problem' ? '#059669' : '#d97706');
    ctx.lineWidth = isSel ? 3 : 2;
    ctx.fillStyle = isSel ? 'rgba(37,99,235,0.12)' : 'rgba(5,150,105,0.06)';
    ctx.fillRect(x1, y1, x2 - x1, y2 - y1);
    ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);

    // Label tag
    const label = '#' + item.question_number + (item.true_answer ? ` (${item.true_answer})` : '');
    ctx.font = 'bold 12px system-ui';
    const tw = ctx.measureText(label).width + 8;
    ctx.fillStyle = ctx.strokeStyle;
    ctx.fillRect(x1, Math.max(0, y1 - 18), tw, 18);
    ctx.fillStyle = '#fff';
    ctx.fillText(label, x1 + 4, Math.max(13, y1 - 5));

    if (isSel) {
      getHandles([x1, y1, x2, y2]).forEach(h => {
        ctx.fillStyle = '#2563eb';
        ctx.fillRect(h.x - HANDLE_SIZE/2, h.y - HANDLE_SIZE/2, HANDLE_SIZE, HANDLE_SIZE);
      });
    }
  });
}

function getHandles([x1, y1, x2, y2]) {
  const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
  return [
    { name: 'nw', x: x1, y: y1 }, { name: 'n', x: mx, y: y1 }, { name: 'ne', x: x2, y: y1 },
    { name: 'w',  x: x1, y: my },                              { name: 'e',  x: x2, y: my },
    { name: 'sw', x: x1, y: y2 }, { name: 's', x: mx, y: y2 }, { name: 'se', x: x2, y: y2 },
  ];
}

function renderSidebar() {
  const page = manifest.pages[pageIdx];
  itemsList.innerHTML = '';
  page.items.forEach((item, i) => {
    const card = document.createElement('div');
    card.className = 'item-card' + (i === selectedIdx ? ' selected' : '');
    card.onclick = () => { selectedIdx = i; render(); renderSidebar(); };

    const row = document.createElement('div');
    row.className = 'item-row';

    const lbl = document.createElement('label');
    lbl.textContent = 'Q#';
    const qInput = document.createElement('input');
    qInput.type = 'number';
    qInput.value = item.question_number;
    qInput.onchange = (e) => { item.question_number = parseInt(e.target.value, 10) || 0; savePage(); render(); };
    qInput.onclick = (e) => e.stopPropagation();
    row.append(lbl, qInput);

    if (page.kind === 'answer') {
      const aInput = document.createElement('input');
      aInput.type = 'text';
      aInput.placeholder = 'true_answer';
      aInput.value = item.true_answer || '';
      aInput.onchange = (e) => { item.true_answer = e.target.value.trim(); savePage(); render(); };
      aInput.onclick = (e) => e.stopPropagation();
      row.appendChild(aInput);
    }

    const delBtn = document.createElement('button');
    delBtn.textContent = '×';
    delBtn.onclick = (e) => {
      e.stopPropagation();
      page.items.splice(i, 1);
      if (selectedIdx === i) selectedIdx = -1;
      else if (selectedIdx > i) selectedIdx--;
      savePage(); render(); renderSidebar(); rebuildPageSelect();
    };
    row.appendChild(delBtn);
    card.appendChild(row);

    // Offscreen crop preview
    const [x1, y1, x2, y2] = item.box_px;
    const cw = Math.max(1, x2 - x1), ch = Math.max(1, y2 - y1);
    const off = document.createElement('canvas');
    off.width = cw; off.height = ch;
    off.getContext('2d').drawImage(pageImg, x1, y1, cw, ch, 0, 0, cw, ch);
    const preview = document.createElement('img');
    preview.className = 'crop-preview';
    preview.src = off.toDataURL('image/png');
    card.appendChild(preview);

    itemsList.appendChild(card);
  });
}

async function savePage() {
  const page = manifest.pages[pageIdx];
  await fetch('/api/save_page', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ page_index: pageIdx, page }),
  });
  statusEl.textContent = `Saved (${page.approved ? 'Approved' : 'Draft'})`;
}

function canvasCoords(evt) {
  const rect = canvas.getBoundingClientRect();
  return [(evt.clientX - rect.left) / scale, (evt.clientY - rect.top) / scale];
}

canvas.addEventListener('mousedown', (evt) => {
  const [px, py] = canvasCoords(evt);
  const page = manifest.pages[pageIdx];

  if (!drawMode && selectedIdx >= 0) {
    const box = page.items[selectedIdx].box_px;
    const handles = getHandles(box.map(v => v * scale));
    const cx = px * scale, cy = py * scale;
    for (const h of handles) {
      if (Math.abs(cx - h.x) <= HANDLE_SIZE && Math.abs(cy - h.y) <= HANDLE_SIZE) {
        dragState = { mode: 'resize', handle: h.name, startX: px, startY: py, origBox: [...box] };
        return;
      }
    }
  }

  if (!drawMode) {
    for (let i = page.items.length - 1; i >= 0; i--) {
      const [x1, y1, x2, y2] = page.items[i].box_px;
      if (px >= x1 && px <= x2 && py >= y1 && py <= y2) {
        selectedIdx = i;
        dragState = { mode: 'move', startX: px, startY: py, origBox: [...page.items[i].box_px] };
        render(); renderSidebar();
        return;
      }
    }
  }

  // Draw new box on empty space or in drawMode
  const maxQ = page.items.reduce((m, it) => Math.max(m, it.question_number || 0), 0);
  const newItem = { question_number: maxQ + 1, box_px: [Math.round(px), Math.round(py), Math.round(px) + 1, Math.round(py) + 1] };
  if (page.kind === 'answer') newItem.true_answer = '';
  page.items.push(newItem);
  selectedIdx = page.items.length - 1;
  dragState = { mode: 'draw', startX: px, startY: py };
  render();
});

window.addEventListener('mousemove', (evt) => {
  if (!dragState) return;
  const [px, py] = canvasCoords(evt);
  const page = manifest.pages[pageIdx];
  const item = page.items[selectedIdx];
  const W = page.width, H = page.height;

  if (dragState.mode === 'move') {
    const dx = px - dragState.startX, dy = py - dragState.startY;
    const [ox1, oy1, ox2, oy2] = dragState.origBox;
    const w = ox2 - ox1, h = oy2 - oy1;
    const nx1 = Math.max(0, Math.min(W - w, Math.round(ox1 + dx)));
    const ny1 = Math.max(0, Math.min(H - h, Math.round(oy1 + dy)));
    item.box_px = [nx1, ny1, nx1 + w, ny1 + h];
  } else if (dragState.mode === 'resize') {
    let [x1, y1, x2, y2] = dragState.origBox;
    const h = dragState.handle;
    if (h.includes('w')) x1 = Math.min(x2 - 10, Math.max(0, Math.round(px)));
    if (h.includes('e')) x2 = Math.max(x1 + 10, Math.min(W, Math.round(px)));
    if (h.includes('n')) y1 = Math.min(y2 - 10, Math.max(0, Math.round(py)));
    if (h.includes('s')) y2 = Math.max(y1 + 10, Math.min(H, Math.round(py)));
    item.box_px = [x1, y1, x2, y2];
  } else if (dragState.mode === 'draw') {
    const x1 = Math.max(0, Math.round(Math.min(dragState.startX, px)));
    const y1 = Math.max(0, Math.round(Math.min(dragState.startY, py)));
    const x2 = Math.min(W, Math.round(Math.max(dragState.startX, px)));
    const y2 = Math.min(H, Math.round(Math.max(dragState.startY, py)));
    item.box_px = [x1, y1, Math.max(x1 + 5, x2), Math.max(y1 + 5, y2)];
  }
  render();
});

window.addEventListener('mouseup', () => {
  if (!dragState) return;
  const page = manifest.pages[pageIdx];
  if (dragState.mode === 'draw' && selectedIdx >= 0) {
    const [x1, y1, x2, y2] = page.items[selectedIdx].box_px;
    if ((x2 - x1) < 15 || (y2 - y1) < 15) {
      page.items.splice(selectedIdx, 1);
      selectedIdx = -1;
    }
  }
  dragState = null;
  if (drawMode) { drawMode = false; drawBtn.classList.remove('active'); }
  savePage();
  render();
  renderSidebar();
  rebuildPageSelect();
});

pageSelect.onchange = () => loadPage(parseInt(pageSelect.value, 10));
document.getElementById('prev-btn').onclick = () => { if (pageIdx > 0) loadPage(pageIdx - 1); };
document.getElementById('next-btn').onclick = () => { if (pageIdx < manifest.pages.length - 1) loadPage(pageIdx + 1); };
document.getElementById('approve-btn').onclick = async () => {
  manifest.pages[pageIdx].approved = true;
  await savePage();
  rebuildPageSelect();
  if (pageIdx < manifest.pages.length - 1) loadPage(pageIdx + 1);
};
drawBtn.onclick = () => { drawMode = !drawMode; drawBtn.classList.toggle('active', drawMode); };
document.getElementById('delete-btn').onclick = () => {
  if (selectedIdx < 0) return;
  manifest.pages[pageIdx].items.splice(selectedIdx, 1);
  selectedIdx = -1;
  savePage(); render(); renderSidebar(); rebuildPageSelect();
};

window.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'INPUT') return;
  if (e.key === 'Enter') { e.preventDefault(); document.getElementById('approve-btn').click(); }
  if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); document.getElementById('delete-btn').click(); }
});

loadManifest();
</script>
</body>
</html>
"""


def create_app(stage_dir: Path) -> Flask:
    app = Flask(__name__)
    manifest_path = stage_dir / "manifest.json"

    @app.route("/")
    def index():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        title = f"{manifest['year']} {manifest['level']} {manifest['format']}"
        return render_template_string(HTML_TEMPLATE, title=title)

    @app.route("/api/manifest")
    def get_manifest():
        return jsonify(json.loads(manifest_path.read_text(encoding="utf-8")))

    @app.route("/api/save_page", methods=["POST"])
    def save_page():
        data = request.get_json(force=True)
        idx = int(data["page_index"])
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["pages"][idx] = data["page"]
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        return jsonify({"ok": True})

    @app.route("/staging/<path:filename>")
    def serve_staging(filename: str):
        return send_from_directory(stage_dir, filename)

    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Local browser UI to review bounding boxes.")
    parser.add_argument("stage_dir", help="Path to staging directory (e.g. staging/2025_state_sprint)")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5055)
    args = parser.parse_args()

    stage_dir = Path(args.stage_dir).resolve()
    if not (stage_dir / "manifest.json").exists():
        raise SystemExit(f"manifest.json not found in {stage_dir}")

    app = create_app(stage_dir)
    print(f"Open http://{args.host}:{args.port} in your browser to review {stage_dir.name}")
    app.run(host=args.host, port=args.port, debug=False)


if __name__ == "__main__":
    main()
