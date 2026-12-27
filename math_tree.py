"""Math Tree topic taxonomy, user-adaptive color/brightness scoring, and topic practice queries."""

import colorsys
import html
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
import sqlalchemy

from ratings import (
    ELO_SCALE,
    INITIAL_USER_RATING,
    MIN_USER_RATING,
    compute_initial_hardness,
    expected_score,
    get_user_rating_info,
)

DEFAULT_TREE_PATH = Path(__file__).resolve().parent / "topic_tree_v2.json"
LESSONS_DIR = Path(__file__).resolve().parent / "lessons"
VOLUME_SATURATION_CAP = 60
RECENT_ATTEMPT_WINDOW = 30
RECENCY_DECAY = 0.93

# Top 27 leaf topics (>= 6 appearances in Chapter Sprint Q1-20 since 2010)
FOUNDATIONAL_TOPIC_IDS = frozenset({
    "alg_single_linear",
    "arith_simple_ratios",
    "geom_perim_basic_area",
    "arith_order_estimation",
    "arith_unit_conversions",
    "arith_frac_ops",
    "arith_percent_basics",
    "alg_word_general",
    "arith_seq_series",
    "arith_drt_basic",
    "stat_mean_missing",
    "nt_prime_fta",
    "prob_fcp_lists",
    "alg_systems_2var",
    "alg_func_eval",
    "alg_exponents",
    "alg_coord_lines",
    "nt_divisibility_rules",
    "geom_polygon_angles",
    "nt_place_value_digits",
    "prob_combinations",
    "alg_word_age_coin_num",
    "prob_casework",
    "alg_radicals",
    "stat_median_mode",
    "arith_decimals_repeating",
    "stat_charts_tables",
})


def has_topic_lesson(topic_id: str, lessons_dir: Path = LESSONS_DIR) -> bool:
    """Return True if a markdown lesson file exists for `topic_id`."""
    if not topic_id or "/" in topic_id or "\\" in topic_id or ".." in topic_id:
        return False
    return (lessons_dir / f"{topic_id}.md").is_file()


def _format_inline_md(text: str) -> str:
    """Format inline markdown (**bold**, *italic*, `code`, [label](url)) while preserving $...$ / $$...$$ math."""
    math_tokens: List[str] = []

    def _save_math(m: re.Match) -> str:
        idx = len(math_tokens)
        math_tokens.append(html.escape(m.group(0), quote=False))
        return f"\x00MATH{idx}\x00"

    protected = re.sub(r"\$\$[\s\S]*?\$\$|\$[^$\n]+?\$", _save_math, text)
    escaped = html.escape(protected, quote=False)
    escaped = re.sub(r"`([^`]+?)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", escaped)

    def _replace_link(m: re.Match) -> str:
        label = m.group(1)
        url = m.group(2).strip()
        if url.startswith(("/", "https://", "http://")):
            return f'<a href="{html.escape(url, quote=True)}">{label}</a>'
        return m.group(0)

    escaped = re.sub(r"\[([^\]]+?)\]\(([^)\s]+)\)", _replace_link, escaped)

    for idx, tok in enumerate(math_tokens):
        escaped = escaped.replace(f"\x00MATH{idx}\x00", tok)
    return escaped


def render_lesson_markdown(md_text: str) -> str:
    """Convert a lesson markdown document into HTML while preserving LaTeX math."""
    lines = md_text.splitlines()
    out: List[str] = []
    in_ul = False
    in_ol = False
    in_quote = False
    in_display_math = False
    math_buf: List[str] = []

    def _close_lists() -> None:
        nonlocal in_ul, in_ol, in_quote
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False
        if in_quote:
            out.append("</blockquote>")
            in_quote = False

    for raw_line in lines:
        stripped = raw_line.strip()

        if in_display_math:
            math_buf.append(raw_line)
            if stripped.endswith("$$"):
                out.append(f"<div class=\"math-block\">{html.escape(chr(10).join(math_buf), quote=False)}</div>")
                math_buf = []
                in_display_math = False
            continue

        if stripped.startswith("$$") and (len(stripped) == 2 or not stripped.endswith("$$")):
            _close_lists()
            in_display_math = True
            math_buf = [raw_line]
            continue

        if not stripped:
            _close_lists()
            continue

        if stripped == "---":
            _close_lists()
            out.append("<hr>")
            continue

        heading_m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if heading_m:
            _close_lists()
            lvl = len(heading_m.group(1))
            out.append(f"<h{lvl}>{_format_inline_md(heading_m.group(2))}</h{lvl}>")
            continue

        if stripped.startswith("> "):
            if not in_quote:
                _close_lists()
                out.append("<blockquote>")
                in_quote = True
            out.append(f"<p>{_format_inline_md(stripped[2:])}</p>")
            continue

        ul_m = re.match(r"^[-*]\s+(.*)$", stripped)
        if ul_m:
            if in_ol or in_quote:
                _close_lists()
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{_format_inline_md(ul_m.group(1))}</li>")
            continue

        ol_m = re.match(r"^\d+\.\s+(.*)$", stripped)
        if ol_m:
            if in_ul or in_quote:
                _close_lists()
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{_format_inline_md(ol_m.group(1))}</li>")
            continue

        _close_lists()
        out.append(f"<p>{_format_inline_md(stripped)}</p>")

    _close_lists()
    return "\n".join(out)


def ensure_lesson_ratings_table(conn) -> None:
    """Ensure the lesson_understanding_ratings table exists."""
    conn.execute(
        sqlalchemy.text(
            """
            CREATE TABLE IF NOT EXISTS lesson_understanding_ratings (
                username VARCHAR(255) NOT NULL,
                topic_id VARCHAR(128) NOT NULL,
                rating INT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (username, topic_id)
            )
            """
        )
    )


def get_user_lesson_ratings(conn, username: str) -> Dict[str, int]:
    """Return a {topic_id: rating (1..5)} mapping for `username`."""
    if not username:
        return {}
    inspector = sqlalchemy.inspect(conn)
    if not inspector.has_table("lesson_understanding_ratings"):
        return {}
    rows = conn.execute(
        sqlalchemy.text(
            "SELECT topic_id, rating FROM lesson_understanding_ratings WHERE username = :u"
        ),
        {"u": username},
    ).fetchall()
    ratings: Dict[str, int] = {}
    for tid, rating in rows:
        try:
            val = int(rating)
        except (TypeError, ValueError):
            continue
        if 1 <= val <= 5:
            ratings[str(tid)] = val
    return ratings


def set_user_lesson_rating(conn, username: str, topic_id: str, rating: int) -> int:
    """Save or update a user's 1..5 understanding rating for a topic lesson."""
    val = int(rating)
    if not (1 <= val <= 5):
        raise ValueError("Rating must be an integer between 1 and 5.")
    ensure_lesson_ratings_table(conn)
    if conn.dialect.name == "sqlite":
        conn.execute(
            sqlalchemy.text(
                """
                INSERT INTO lesson_understanding_ratings (username, topic_id, rating, updated_at)
                VALUES (:u, :t, :r, CURRENT_TIMESTAMP)
                ON CONFLICT(username, topic_id) DO UPDATE SET
                    rating = excluded.rating,
                    updated_at = CURRENT_TIMESTAMP
                """
            ),
            {"u": username, "t": topic_id, "r": val},
        )
    else:
        conn.execute(
            sqlalchemy.text(
                """
                INSERT INTO lesson_understanding_ratings (username, topic_id, rating, updated_at)
                VALUES (:u, :t, :r, CURRENT_TIMESTAMP)
                ON DUPLICATE KEY UPDATE
                    rating = VALUES(rating),
                    updated_at = CURRENT_TIMESTAMP
                """
            ),
            {"u": username, "t": topic_id, "r": val},
        )
    return val


MINIS_JSON_PATH = Path(__file__).resolve().parent / "mathcounts_minis.json"
# Pilot rollout: embed videos only on this leaf first before enabling all mapped leaves
PILOT_MINI_TOPICS = {"geom_special_right"}


def _render_minis_html(topic_id: str) -> str:
    """Return HTML snippet of embedded MATHCOUNTS Minis videos for a topic (pilot-scoped)."""
    if topic_id not in PILOT_MINI_TOPICS or not MINIS_JSON_PATH.exists():
        return ""
    try:
        data = json.loads(MINIS_JSON_PATH.read_text(encoding="utf-8"))
        vids = (data.get("topics") or {}).get(topic_id) or []
    except Exception:
        return ""
    if not vids:
        return ""
    cards = []
    for v in vids:
        vid = html.escape(v["video_id"])
        title = html.escape(v["title"])
        cards.append(
            f'<div style="margin-bottom: 16px;">'
            f'<div style="font-size: 13px; font-weight: 600; color: #cbd5e1; margin-bottom: 6px;">{title}</div>'
            f'<div style="position: relative; width: 100%; max-width: 560px; aspect-ratio: 16 / 9; border-radius: 8px; overflow: hidden; border: 1px solid #334155;">'
            f'<iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{title}" '
            f'style="width: 100%; height: 100%; border: 0;" '
            f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
            f'allowfullscreen loading="lazy"></iframe>'
            f'</div>'
            f'</div>'
        )
    count_label = f"{len(vids)} video" if len(vids) == 1 else f"{len(vids)} videos"
    return (
        '<hr style="border: none; border-top: 1px solid #334155; margin: 22px 0 16px;">'
        '<details style="background: rgba(15, 23, 42, 0.45); border: 1px solid #334155; border-radius: 8px; padding: 10px 14px;">'
        f'<summary style="cursor: pointer; font-weight: 600; color: #e2e8f0; user-select: none;">'
        f'🎬 Related MATHCOUNTS Minis ({count_label}) — click to expand'
        f'</summary>'
        '<div style="margin-top: 14px;">'
        + "".join(cards)
        + '</div>'
        '</details>'
    )


def load_topic_lesson(
    topic_id: str,
    tree_path: Path = DEFAULT_TREE_PATH,
    lessons_dir: Path = LESSONS_DIR,
) -> Optional[Dict[str, Any]]:
    """Load and render the lesson for `topic_id`, or return None if unavailable."""
    if not has_topic_lesson(topic_id, lessons_dir):
        return None
    cfg = load_topic_tree_config(tree_path)
    meta = cfg["by_id"].get(topic_id)
    if not meta:
        return None
    md_text = (lessons_dir / f"{topic_id}.md").read_text(encoding="utf-8")
    return {
        "id": topic_id,
        "name": meta.get("display_name") or meta.get("name") or topic_id,
        "description": meta.get("description", ""),
        "html": render_lesson_markdown(md_text) + _render_minis_html(topic_id),
    }


def load_topic_tree_config(tree_path: Path = DEFAULT_TREE_PATH) -> Dict[str, Any]:
    """Load topic_tree_v2.json (recursive 2-4 level tree) and build lookup maps."""
    data = json.loads(Path(tree_path).read_text(encoding="utf-8"))
    by_id: Dict[str, Dict[str, Any]] = {}
    db_cls_to_id: Dict[str, str] = {}
    subtopic_to_parent: Dict[str, str] = {}
    descendant_leaves: Dict[str, List[str]] = {}
    leaf_to_top: Dict[str, str] = {}
    leaf_ids: set = set()

    def _walk(node: Dict[str, Any], top_id: str, parent_id: Optional[str]) -> List[str]:
        nid = node["id"]
        by_id[nid] = node
        if parent_id is not None:
            subtopic_to_parent[nid] = parent_id
        children = node.get("children") or []
        if not children:
            leaf_ids.add(nid)
            leaf_to_top[nid] = top_id
            descendant_leaves[nid] = [nid]
            return [nid]
        leaves_under: List[str] = []
        for ch in children:
            leaves_under.extend(_walk(ch, top_id, nid))
        descendant_leaves[nid] = leaves_under
        return leaves_under

    for cat in data.get("topics", []):
        cid = cat["id"]
        db_cls_to_id[cat["db_classification"]] = cid
        _walk(cat, cid, None)

    return {
        "raw": data,
        "by_id": by_id,
        "db_cls_to_id": db_cls_to_id,
        "subtopic_to_parent": subtopic_to_parent,
        "descendant_leaves": descendant_leaves,
        "leaf_to_top": leaf_to_top,
        "leaf_ids": leaf_ids,
    }


def hsv_to_hex(h_deg: float, s_pct: float, v_pct: float) -> str:
    """Convert HSV (hue in [0, 360], s & v in [0, 100]) to #RRGGBB hex string."""
    h = max(0.0, min(360.0, float(h_deg))) / 360.0
    s = max(0.0, min(100.0, float(s_pct))) / 100.0
    v = max(0.0, min(100.0, float(v_pct))) / 100.0
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return "#{:02x}{:02x}{:02x}".format(int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))


def _score_to_outcome(result_code: Any) -> Optional[float]:
    if result_code == 2:
        return 1.0
    if result_code == 1:
        return 0.5
    if result_code == 0:
        return 0.0
    return None


def compute_user_adaptive_colors(nodes: List[Dict[str, Any]]) -> None:
    """
    Mutate each node in `nodes` in-place to add `normalized_score`, `hue`, `fill_color`,
    and `border_color` using user-adaptive hue (red->green) and volume brightness (0->black, 30+->vivid).
    """
    attempted = [n for n in nodes if n.get("attempts", 0) > 0 and n.get("weighted_score") is not None]

    if len(attempted) >= 2:
        scores = [n["weighted_score"] for n in attempted]
        s_min = min(scores)
        s_max = max(scores)
        span = s_max - s_min
        eff_span = max(span, 0.25)

        if s_max >= 0.65:
            top_norm = 1.0
        elif s_max <= 0.25:
            top_norm = 0.30
        else:
            top_norm = 0.30 + 0.70 * ((s_max - 0.25) / 0.40)

        for n in attempted:
            s_raw = n["weighted_score"]
            norm = top_norm - (s_max - s_raw) / eff_span
            n["normalized_score"] = round(max(0.0, min(1.0, norm)), 4)
    elif len(attempted) == 1:
        s_raw = attempted[0]["weighted_score"]
        attempted[0]["normalized_score"] = round(max(0.0, min(1.0, s_raw)), 4)

    for n in nodes:
        attempts = n.get("attempts", 0)
        if attempts <= 0 or n.get("normalized_score") is None:
            n["normalized_score"] = None
            n["hue"] = None
            n["fill_color"] = "#111318"
            n["border_color"] = "#334155"
            continue

        norm = n["normalized_score"]
        hue = 120.0 * norm  # 0 (red) -> 60 (yellow) -> 120 (green)
        vol_ratio = min(1.0, attempts / float(VOLUME_SATURATION_CAP))
        # Smooth sqrt curve so low-volume attempted nodes (1-3) are clearly distinct from black
        vol_curved = math.sqrt(vol_ratio)
        sat = 5.0 + 80.0 * vol_curved   # 5% -> 85%
        val = 10.0 + 75.0 * vol_curved   # 34% -> 85%

        n["hue"] = round(hue, 1)
        n["fill_color"] = hsv_to_hex(hue, sat, val)
        n["border_color"] = hsv_to_hex(hue, min(95.0, sat + 8.0), min(98.0, val + 14.0))


def compute_recency_weighted_stats(
    items: Sequence[Tuple[float, float]],
    window: int = RECENT_ATTEMPT_WINDOW,
    decay: float = RECENCY_DECAY,
) -> Tuple[Optional[float], Optional[float], Optional[float]]:
    """Compute (accuracy, weighted_score, avg_hardness) over the last `window` attempts with exponential decay."""
    if not items:
        return None, None, None

    recent = items[-window:] if window > 0 else items
    n = len(recent)
    decay_sum = 0.0
    raw_weighted_sum = 0.0
    total_weight = 0.0
    weighted_sum = 0.0

    for idx, (y, w) in enumerate(recent):
        age = n - 1 - idx
        d = decay ** age
        decay_sum += d
        raw_weighted_sum += y * d
        eff_w = w * d
        total_weight += eff_w
        weighted_sum += y * eff_w

    accuracy = round(raw_weighted_sum / decay_sum, 4) if decay_sum > 0 else 0.0
    weighted_score = round(weighted_sum / total_weight, 4) if total_weight > 0 else 0.0
    avg_hardness = round(total_weight / decay_sum, 1) if decay_sum > 0 else 0.0
    return accuracy, weighted_score, avg_hardness


def _finalize_node_stats(
    node_meta: Dict[str, Any],
    items: List[Tuple[float, float]],
    level: int,
) -> Dict[str, Any]:
    """Compute aggregate stats from chronologically ordered (outcome, weight) pairs for a topic node."""
    attempts = len(items)
    if attempts == 0:
        return {
            "id": node_meta["id"],
            "name": node_meta.get("display_name") or node_meta.get("name"),
            "description": node_meta.get("description", ""),
            "db_classification": node_meta.get("db_classification"),
            "level": level,
            "attempts": 0,
            "solved": 0,
            "accuracy": None,
            "weighted_score": None,
            "avg_hardness": None,
        }

    accuracy, weighted_score, avg_hardness = compute_recency_weighted_stats(items)
    solved = sum(1 for y, _ in items if y >= 0.5)

    return {
        "id": node_meta["id"],
        "name": node_meta.get("display_name") or node_meta.get("name"),
        "description": node_meta.get("description", ""),
        "db_classification": node_meta.get("db_classification"),
        "level": level,
        "attempts": attempts,
        "solved": solved,
        "accuracy": accuracy,
        "weighted_score": weighted_score,
        "avg_hardness": avg_hardness,
    }


def _aggregate_parent_stats_from_children(
    node: Dict[str, Any],
    child_nodes: List[Dict[str, Any]],
) -> None:
    """
    Set a parent node's weighted_score, accuracy, and avg_hardness from its attempted children
    (weighted by each child's effective attempt count up to RECENT_ATTEMPT_WINDOW) so parent
    scores always stay bounded by their children's scores.
    """
    attempted = [
        c for c in child_nodes
        if c.get("attempts", 0) > 0 and c.get("weighted_score") is not None
    ]
    if not attempted:
        return

    weights = [min(int(c["attempts"]), RECENT_ATTEMPT_WINDOW) for c in attempted]
    total_w = sum(weights)
    if total_w <= 0:
        return

    node["weighted_score"] = round(
        sum(float(c["weighted_score"]) * w for c, w in zip(attempted, weights)) / total_w,
        4,
    )
    acc_pairs = [(float(c["accuracy"]), w) for c, w in zip(attempted, weights) if c.get("accuracy") is not None]
    if acc_pairs:
        acc_w = sum(w for _, w in acc_pairs)
        node["accuracy"] = round(sum(v * w for v, w in acc_pairs) / acc_w, 4)
    hard_pairs = [(float(c["avg_hardness"]), w) for c, w in zip(attempted, weights) if c.get("avg_hardness") is not None]
    if hard_pairs:
        hard_w = sum(w for _, w in hard_pairs)
        node["avg_hardness"] = round(sum(v * w for v, w in hard_pairs) / hard_w, 1)


def build_math_tree_data(
    conn,
    username: str,
    tree_path: Path = DEFAULT_TREE_PATH,
) -> Dict[str, Any]:
    """
    Build the full recursive Math Tree payload (up to 4 levels) for `username`
    with user-adaptive colors at every level.
    """
    cfg = load_topic_tree_config(tree_path)
    raw_tree = cfg["raw"]
    db_cls_to_id = cfg["db_cls_to_id"]
    descendant_leaves = cfg["descendant_leaves"]
    leaf_to_top = cfg["leaf_to_top"]
    leaf_ids = cfg["leaf_ids"]

    l1_items: Dict[str, List[Tuple[float, float]]] = {cat["id"]: [] for cat in raw_tree["topics"]}
    # Track (attempt_idx, outcome, weight) per leaf so internal nodes can deduplicate multi-tagged attempts
    leaf_indexed_items: Dict[str, List[Tuple[int, float, float]]] = {lid: [] for lid in leaf_ids}

    tbl_name = f"results_{username}"
    inspector = sqlalchemy.inspect(conn)
    has_results = inspector.has_table(tbl_name)
    has_problem_topics = inspector.has_table("problem_topics")

    if has_results:
        prob_cols = {c["name"] for c in inspector.get_columns("problems")} if inspector.has_table("problems") else set()
        if "hardness" in prob_cols and "initial_hardness" in prob_cols:
            h_expr = "COALESCE(p.hardness, p.initial_hardness, 50.0)"
        else:
            h_expr = "50.0"

        rows = conn.execute(
            sqlalchemy.text(
                f"SELECT r.problem_id, r.result, p.classification, {h_expr} AS weight "
                f"FROM `{tbl_name}` r "
                "LEFT JOIN problems p ON r.problem_id = p.id "
                "ORDER BY r.id ASC"
            )
        ).fetchall()

        topic_map: Dict[int, List[str]] = {}
        if has_problem_topics and rows:
            pids = sorted({int(r[0]) for r in rows if r[0] is not None})
            if pids:
                pt_rows = conn.execute(
                    sqlalchemy.text(
                        "SELECT problem_id, topic_id FROM problem_topics WHERE problem_id IN :pids"
                    ).bindparams(sqlalchemy.bindparam("pids", expanding=True)),
                    {"pids": pids},
                ).fetchall()
                for pid, tid in pt_rows:
                    topic_map.setdefault(int(pid), []).append(str(tid))

        for attempt_idx, (pid, res_code, cls_val, weight) in enumerate(rows):
            outcome = _score_to_outcome(res_code)
            if outcome is None:
                continue
            w = max(1.0, float(weight or 50.0))
            pid_int = int(pid) if pid is not None else None
            subtopics = topic_map.get(pid_int, []) if pid_int is not None else []

            # Level 1 attribution: prefer problems.classification, fallback to top-level ancestor of primary leaf
            l1_id = db_cls_to_id.get((cls_val or "").strip())
            if not l1_id and subtopics:
                l1_id = leaf_to_top.get(subtopics[0])
            if l1_id and l1_id in l1_items:
                l1_items[l1_id].append((outcome, w))

            # Leaf attribution from problem_topics
            for sid in subtopics:
                if sid in leaf_indexed_items:
                    leaf_indexed_items[sid].append((attempt_idx, outcome, w))

    l1_counts: Dict[str, int] = {cat["id"]: 0 for cat in raw_tree["topics"]}
    if inspector.has_table("problems"):
        cls_rows = conn.execute(
            sqlalchemy.text(
                "SELECT classification, COUNT(*) FROM problems "
                "WHERE classification IS NOT NULL GROUP BY classification"
            )
        ).fetchall()
        for cls_val, cnt in cls_rows:
            l1_id = db_cls_to_id.get((cls_val or "").strip())
            if l1_id:
                l1_counts[l1_id] = int(cnt or 0)

    leaf_problem_sets: Dict[str, set] = {lid: set() for lid in leaf_ids}
    if has_problem_topics:
        pt_all_rows = conn.execute(
            sqlalchemy.text("SELECT problem_id, topic_id FROM problem_topics")
        ).fetchall()
        for pid, tid in pt_all_rows:
            if tid in leaf_problem_sets and pid is not None:
                leaf_problem_sets[tid].add(int(pid))

    user_rating = INITIAL_USER_RATING
    if username and inspector.has_table("users"):
        user_rating = get_user_rating_info(conn, username)["rating"]

    lesson_ratings = get_user_lesson_ratings(conn, username)

    def _build_node(node_meta: Dict[str, Any], level: int) -> Dict[str, Any]:
        nid = node_meta["id"]
        children_meta = node_meta.get("children") or []

        if level == 1:
            items = l1_items.get(nid, [])
            p_count = l1_counts.get(nid, 0)
            if p_count == 0 and children_meta:
                pset: set = set()
                for lid in descendant_leaves.get(nid, []):
                    pset.update(leaf_problem_sets.get(lid, ()))
                p_count = len(pset)
        else:
            seen_attempts: Dict[int, Tuple[float, float]] = {}
            pset = set()
            for lid in descendant_leaves.get(nid, []):
                for a_idx, outcome, w in leaf_indexed_items.get(lid, []):
                    if a_idx not in seen_attempts:
                        seen_attempts[a_idx] = (outcome, w)
                pset.update(leaf_problem_sets.get(lid, ()))
            items = [seen_attempts[k] for k in sorted(seen_attempts)]
            p_count = len(pset)

        node = _finalize_node_stats(node_meta, items, level=level)
        node["problem_count"] = p_count
        node["has_lesson"] = has_topic_lesson(nid)
        node["is_foundational"] = nid in FOUNDATIONAL_TOPIC_IDS
        node["understanding_rating"] = lesson_ratings.get(nid)

        if children_meta:
            child_nodes = [_build_node(ch, level + 1) for ch in children_meta]
            compute_user_adaptive_colors(child_nodes)
            node["children"] = child_nodes
            _aggregate_parent_stats_from_children(node, child_nodes)
        else:
            node["children"] = []

        node["topic_rating"] = compute_topic_effective_rating(
            user_rating, node["attempts"], node["weighted_score"], node["avg_hardness"]
        )
        return node

    l1_nodes = [_build_node(cat, level=1) for cat in raw_tree["topics"]]
    compute_user_adaptive_colors(l1_nodes)

    total_attempts = sum(n["attempts"] for n in l1_nodes)
    return {
        "username": username,
        "user_rating": round(float(user_rating), 1),
        "total_attempts": total_attempts,
        "volume_cap": VOLUME_SATURATION_CAP,
        "rated_lessons_count": len(lesson_ratings),
        "topics": l1_nodes,
    }


def build_foundational_tree(tree_path: Path = DEFAULT_TREE_PATH) -> List[Dict[str, Any]]:
    """Return a pruned topic tree containing only FOUNDATIONAL_TOPIC_IDS and their ancestors."""
    raw_tree = load_topic_tree_config(tree_path)["raw"]

    def _prune(node: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        nid = node["id"]
        is_found = nid in FOUNDATIONAL_TOPIC_IDS
        pruned_children = []
        for ch in node.get("children") or []:
            kept = _prune(ch)
            if kept is not None:
                pruned_children.append(kept)
        if not is_found and not pruned_children:
            return None
        return {
            "id": nid,
            "name": node.get("display_name") or node.get("name") or nid,
            "description": node.get("description", ""),
            "is_foundational": is_found,
            "has_lesson": has_topic_lesson(nid),
            "children": pruned_children,
        }

    result = []
    for top in raw_tree["topics"]:
        kept = _prune(top)
        if kept is not None:
            result.append(kept)
    return result


def get_chapter_sprint_topic_prevalence(
    conn,
    min_year: int = 2010,
    max_question_number: Optional[int] = 20,
    username: Optional[str] = None,
    tree_path: Path = DEFAULT_TREE_PATH,
) -> Dict[str, Any]:
    """
    Compute leaf topic prevalence across Chapter Sprint problems from `min_year` onward
    (optionally restricted to Q1-`max_question_number`), counting both primary and
    secondary topic tags from `problem_topics`. If `username` is provided, also attach
    that user's lesson `understanding_rating` and recency-weighted `weighted_score`.
    """
    cfg = load_topic_tree_config(tree_path)
    raw_tree = cfg["raw"]

    leaf_meta: Dict[str, Dict[str, Any]] = {}

    def _collect_leaves(node: Dict[str, Any], ancestors: List[str]) -> None:
        name = node.get("display_name") or node.get("name") or node["id"]
        children = node.get("children") or []
        if not children:
            leaf_meta[node["id"]] = {
                "id": node["id"],
                "name": name,
                "category": ancestors[0] if ancestors else "",
                "path": " > ".join(ancestors),
                "is_foundational": node["id"] in FOUNDATIONAL_TOPIC_IDS,
                "has_lesson": has_topic_lesson(node["id"]),
                "primary_count": 0,
                "secondary_count": 0,
                "total_count": 0,
                "understanding_rating": None,
                "weighted_score": None,
                "attempts": 0,
                "topic_rating": INITIAL_USER_RATING,
                "fill_color": None,
                "border_color": None,
            }
        else:
            next_ancestors = ancestors + [name]
            for ch in children:
                _collect_leaves(ch, next_ancestors)

    for top in raw_tree["topics"]:
        _collect_leaves(top, [])

    user_rating = INITIAL_USER_RATING
    if username:
        tree_data = build_math_tree_data(conn, username, tree_path=tree_path)
        user_rating = float(tree_data.get("user_rating") or INITIAL_USER_RATING)

        def _attach_user_stats(nodes: List[Dict[str, Any]]) -> None:
            for node in nodes:
                children = node.get("children") or []
                if children:
                    _attach_user_stats(children)
                else:
                    meta = leaf_meta.get(node["id"])
                    if meta is not None:
                        meta["understanding_rating"] = node.get("understanding_rating")
                        meta["weighted_score"] = node.get("weighted_score")
                        meta["attempts"] = int(node.get("attempts") or 0)
                        meta["topic_rating"] = (
                            float(node["topic_rating"])
                            if node.get("topic_rating") is not None
                            else user_rating
                        )
                        meta["fill_color"] = node.get("fill_color")
                        meta["border_color"] = node.get("border_color")

        _attach_user_stats(tree_data.get("topics") or [])

    problem_ids = set()
    primary_tags = 0
    secondary_tags = 0

    inspector = sqlalchemy.inspect(conn)
    if inspector.has_table("problems") and inspector.has_table("problem_topics"):
        rows = conn.execute(
            sqlalchemy.text(
                "SELECT p.id, p.year, p.question_number, pt.topic_id, pt.is_primary "
                "FROM problems p "
                "LEFT JOIN problem_topics pt ON pt.problem_id = p.id "
                "WHERE LOWER(p.format) = 'sprint' AND LOWER(p.level) = 'chapter'"
            )
        ).fetchall()
        for pid, year_val, qnum_val, tid, is_primary in rows:
            try:
                year_int = int(str(year_val).strip())
            except (TypeError, ValueError):
                continue
            if year_int < min_year:
                continue
            if max_question_number is not None:
                try:
                    qnum_int = int(str(qnum_val).strip())
                except (TypeError, ValueError):
                    continue
                if qnum_int < 1 or qnum_int > max_question_number:
                    continue
            problem_ids.add(int(pid))
            if tid in leaf_meta:
                meta = leaf_meta[tid]
                if bool(is_primary):
                    meta["primary_count"] += 1
                    primary_tags += 1
                else:
                    meta["secondary_count"] += 1
                    secondary_tags += 1
                meta["total_count"] += 1

    problem_count = len(problem_ids)
    sorted_topics = sorted(
        leaf_meta.values(),
        key=lambda t: (-t["total_count"], -t["primary_count"], t["name"].lower()),
    )
    max_total = sorted_topics[0]["total_count"] if sorted_topics else 0

    for idx, topic in enumerate(sorted_topics, start=1):
        topic["rank"] = idx
        topic["pct_of_problems"] = (
            (100.0 * topic["total_count"] / problem_count) if problem_count > 0 else 0.0
        )
        topic["bar_pct"] = (
            (100.0 * topic["total_count"] / max_total) if max_total > 0 else 0.0
        )

    recommended_topic = pick_recommended_topic(sorted_topics)

    return {
        "min_year": min_year,
        "max_question_number": max_question_number,
        "problem_count": problem_count,
        "total_tags": primary_tags + secondary_tags,
        "primary_tags": primary_tags,
        "secondary_tags": secondary_tags,
        "user_rating": round(user_rating, 1),
        "recommended_topic": recommended_topic,
        "topics": sorted_topics,
    }


def pick_recommended_topic(topics: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Pick the single leaf topic where a student can most easily improve their expected
    Chapter Sprint Q1-20 performance, maximizing `frequency * improvement_gap`.
    """
    candidates = [t for t in topics if t.get("total_count", 0) > 0]
    if not candidates:
        return None
    core_candidates = [t for t in candidates if t.get("is_foundational")]
    if core_candidates:
        candidates = core_candidates

    best_topic: Optional[Dict[str, Any]] = None
    best_key: Optional[Tuple[float, int, int, str]] = None

    for t in candidates:
        attempts = int(t.get("attempts") or 0)
        ws = t.get("weighted_score")
        ur = t.get("understanding_rating")
        freq = float(t.get("total_count") or 0)

        if attempts > 0 and ws is not None:
            gap = max(0.05, 1.0 - float(ws))
            if ur is not None:
                # Lightly nudge down/up using self-reported understanding
                ur_gap = max(0.0, (5.0 - float(ur)) / 4.0)
                gap = 0.85 * gap + 0.15 * ur_gap
        elif ur is not None:
            est_mastery = 0.15 + 0.15 * float(ur)  # 1->0.30, 5->0.90
            gap = max(0.05, 1.0 - est_mastery)
        else:
            # Unattempted and unrated: high opportunity, slightly below a proven very weak spot
            gap = 0.65

        expected_gain = freq * gap
        key = (expected_gain, int(t.get("total_count") or 0), int(t.get("primary_count") or 0), t.get("name", ""))
        if best_key is None or key > best_key:
            best_key = key
            best_topic = t

    if best_topic is None:
        return None

    pct = best_topic.get("pct_of_problems", 0.0)
    attempts = int(best_topic.get("attempts") or 0)
    ws = best_topic.get("weighted_score")
    ur = best_topic.get("understanding_rating")
    if attempts > 0 and ws is not None:
        score_pct = int(round(float(ws) * 100))
        if score_pct < 60:
            reason = f"Appears on {pct:.1f}% of Q1–20 problems and your weighted score is {score_pct}% ({attempts} attempt{'s' if attempts != 1 else ''}) — big room to gain points."
        else:
            reason = f"Appears on {pct:.1f}% of Q1–20 problems — sharpening from {score_pct}% ({attempts} attempt{'s' if attempts != 1 else ''}) gives strong score impact."
    elif ur is not None:
        reason = f"Appears on {pct:.1f}% of Q1–20 problems — rated {ur}/5 understanding with no practice attempts yet."
    else:
        reason = f"Appears on {pct:.1f}% of Q1–20 problems and you haven't practiced or rated it yet — great place to start."

    rec = dict(best_topic)
    rec["reason"] = reason
    return rec


def slider_to_hardness_offset(slider_val: float) -> float:
    """
    Map customized-hardness slider value in [0, 100] to hardness offset relative to
    the user's effective topic rating, linear in expected solve probability:
      - 0   ("Feel Good"): 95% solve probability (~ -63.94)
      - 50  ("Learn"):     57.5% (~58%) solve probability (~ -6.56)
      - 100 ("Rage Quit"): 20% solve probability (~ +30.10)
    """
    s = max(0.0, min(100.0, float(slider_val)))
    p = 0.95 - 0.0075 * s
    return 50.0 * math.log10((1.0 - p) / p)


def compute_topic_effective_rating(
    user_rating: float,
    attempts: int,
    weighted_score: Optional[float],
    avg_hardness: Optional[float],
) -> float:
    """
    Compute the user's effective rating in a specific topic by adjusting their global
    rating with their difficulty-weighted historic performance in that topic.
    """
    base_r = float(user_rating)
    if attempts <= 0 or weighted_score is None or avg_hardness is None:
        return round(max(MIN_USER_RATING, base_r), 2)

    p_exp = expected_score(base_r, float(avg_hardness))
    confidence = float(attempts) / (float(attempts) + 5.0)
    delta = confidence * ELO_SCALE * (float(weighted_score) - p_exp)
    return round(max(MIN_USER_RATING, base_r + delta), 2)


def _get_seen_ids(conn, inspector, username: Optional[str]) -> set:
    seen_ids = set()
    if username:
        tbl_name = f"results_{username}"
        if inspector.has_table(tbl_name):
            seen_rows = conn.execute(
                sqlalchemy.text(f"SELECT DISTINCT problem_id FROM `{tbl_name}`")
            ).fetchall()
            seen_ids = {int(r[0]) for r in seen_rows if r[0] is not None}
    return seen_ids


def _get_topic_candidate_ids(conn, cfg: Dict[str, Any], meta: Dict[str, Any], topic_id: str, has_pt: bool) -> List[int]:
    candidate_ids: List[int] = []
    leaf_ids = cfg["descendant_leaves"].get(topic_id, [topic_id])

    if "db_classification" in meta:
        db_cls = meta["db_classification"]
        if has_pt and leaf_ids:
            rows = conn.execute(
                sqlalchemy.text(
                    "SELECT DISTINCT p.id FROM problems p "
                    "LEFT JOIN problem_topics pt ON p.id = pt.problem_id "
                    "WHERE p.classification = :cls OR pt.topic_id IN :tids "
                    "ORDER BY p.id ASC"
                ).bindparams(sqlalchemy.bindparam("tids", expanding=True)),
                {"cls": db_cls, "tids": leaf_ids},
            ).fetchall()
        else:
            rows = conn.execute(
                sqlalchemy.text(
                    "SELECT id FROM problems WHERE classification = :cls ORDER BY id ASC"
                ),
                {"cls": db_cls},
            ).fetchall()
        candidate_ids = [int(r[0]) for r in rows]
    else:
        if has_pt and leaf_ids:
            rows = conn.execute(
                sqlalchemy.text(
                    "SELECT pt.problem_id FROM problem_topics pt "
                    "WHERE pt.topic_id IN :tids "
                    "GROUP BY pt.problem_id "
                    "ORDER BY MAX(pt.is_primary) DESC, pt.problem_id ASC"
                ).bindparams(sqlalchemy.bindparam("tids", expanding=True)),
                {"tids": leaf_ids},
            ).fetchall()
            candidate_ids = [int(r[0]) for r in rows]

        if not candidate_ids:
            cur_id = topic_id
            while cur_id in cfg["subtopic_to_parent"]:
                cur_id = cfg["subtopic_to_parent"][cur_id]
            parent_meta = cfg["by_id"].get(cur_id)
            if parent_meta and "db_classification" in parent_meta:
                rows = conn.execute(
                    sqlalchemy.text(
                        "SELECT id FROM problems WHERE classification = :cls ORDER BY id ASC"
                    ),
                    {"cls": parent_meta["db_classification"]},
                ).fetchall()
                candidate_ids = [int(r[0]) for r in rows]
    return candidate_ids


def _filter_out_mathcounts(conn, candidate_ids: List[int]) -> List[int]:
    """Remove MATHCOUNTS (sprint, target, team) problem IDs from candidate_ids."""
    if not candidate_ids:
        return []
    placeholders = ", ".join(f":mc_{i}" for i in range(len(candidate_ids)))
    params = {f"mc_{i}": pid for i, pid in enumerate(candidate_ids)}
    rows = conn.execute(
        sqlalchemy.text(
            f"SELECT id FROM problems WHERE id IN ({placeholders}) "
            "AND LOWER(COALESCE(format, '')) NOT IN ('sprint', 'target', 'team')"
        ),
        params,
    ).fetchall()
    allowed = {int(r[0]) for r in rows}
    return [pid for pid in candidate_ids if pid in allowed]


def fetch_problems_for_topic(
    conn,
    topic_id: str,
    username: Optional[str] = None,
    limit: int = 50,
    tree_path: Path = DEFAULT_TREE_PATH,
    exclude_mathcounts: bool = False,
) -> Tuple[Optional[str], List[int]]:
    """
    Fetch problem IDs for a Level-1 or Level-2 `topic_id`, prioritizing unseen problems
    for `username`. Returns (display_name, problem_ids).
    """
    cfg = load_topic_tree_config(tree_path)
    meta = cfg["by_id"].get(topic_id)
    if not meta:
        return None, []

    display_name = meta.get("display_name") or meta.get("name")
    inspector = sqlalchemy.inspect(conn)
    has_pt = inspector.has_table("problem_topics")

    seen_ids = _get_seen_ids(conn, inspector, username)
    candidate_ids = _get_topic_candidate_ids(conn, cfg, meta, topic_id, has_pt)
    if exclude_mathcounts:
        candidate_ids = _filter_out_mathcounts(conn, candidate_ids)

    unseen = [pid for pid in candidate_ids if pid not in seen_ids]
    seen = [pid for pid in candidate_ids if pid in seen_ids]
    ordered = (unseen + seen)[:limit]
    return display_name, ordered


def fetch_problems_for_topic_customized(
    conn,
    topic_id: str,
    username: Optional[str] = None,
    slider_val: float = 50.0,
    limit: int = 50,
    tree_path: Path = DEFAULT_TREE_PATH,
    exclude_mathcounts: bool = False,
) -> Dict[str, Any]:
    """
    Fetch problem IDs for `topic_id` centered around a customized mid-hardness derived
    from the user's global rating, historic performance in the topic, and slider position.
    Returns a dict with `topic_name`, `problem_ids`, `target_hardness`, `effective_rating`,
    `max_available_hardness`, `too_hard`, and `message`.
    """
    cfg = load_topic_tree_config(tree_path)
    meta = cfg["by_id"].get(topic_id)
    if not meta:
        return {
            "topic_name": None,
            "problem_ids": [],
            "target_hardness": None,
            "effective_rating": None,
            "max_available_hardness": None,
            "too_hard": False,
            "message": "Unknown topic.",
        }

    display_name = meta.get("display_name") or meta.get("name")
    inspector = sqlalchemy.inspect(conn)
    has_pt = inspector.has_table("problem_topics")

    candidate_ids = _get_topic_candidate_ids(conn, cfg, meta, topic_id, has_pt)
    if exclude_mathcounts:
        candidate_ids = _filter_out_mathcounts(conn, candidate_ids)
    if not candidate_ids:
        return {
            "topic_name": display_name,
            "problem_ids": [],
            "target_hardness": None,
            "effective_rating": None,
            "max_available_hardness": None,
            "too_hard": False,
            "message": f"No problems found for topic: {display_name}.",
        }

    prob_cols = {c["name"] for c in inspector.get_columns("problems")} if inspector.has_table("problems") else set()
    select_cols = ["id"]
    for col in ("hardness", "initial_hardness", "question_number", "level", "format"):
        select_cols.append(col if col in prob_cols else f"NULL AS {col}")

    prob_rows = conn.execute(
        sqlalchemy.text(
            f"SELECT {', '.join(select_cols)} FROM problems WHERE id IN :pids"
        ).bindparams(sqlalchemy.bindparam("pids", expanding=True)),
        {"pids": candidate_ids},
    ).fetchall()

    hardness_map: Dict[int, float] = {}
    for pid, h, init_h, q_num, level, fmt in prob_rows:
        pid_int = int(pid)
        if h is not None:
            eff_h = float(h)
        elif init_h is not None:
            eff_h = float(init_h)
        elif q_num is not None or level is not None or fmt is not None:
            eff_h = compute_initial_hardness(q_num, level, fmt)
        else:
            eff_h = 50.0
        hardness_map[pid_int] = eff_h

    user_rating = INITIAL_USER_RATING
    if username and inspector.has_table("users"):
        user_rating = get_user_rating_info(conn, username)["rating"]

    seen_ids = set()
    topic_items: List[Tuple[float, float]] = []
    if username:
        tbl_name = f"results_{username}"
        if inspector.has_table(tbl_name):
            res_rows = conn.execute(
                sqlalchemy.text(f"SELECT problem_id, result FROM `{tbl_name}` ORDER BY id ASC")
            ).fetchall()
            cand_set = set(candidate_ids)
            for pid, res_code in res_rows:
                if pid is None:
                    continue
                pid_int = int(pid)
                seen_ids.add(pid_int)
                if pid_int in cand_set:
                    outcome = _score_to_outcome(res_code)
                    if outcome is not None:
                        w = max(1.0, hardness_map.get(pid_int, 50.0))
                        topic_items.append((outcome, w))

    _, weighted_score, avg_hardness = compute_recency_weighted_stats(topic_items)

    effective_rating = compute_topic_effective_rating(
        user_rating, len(topic_items), weighted_score, avg_hardness
    )
    target_hardness = round(max(1.0, effective_rating + slider_to_hardness_offset(slider_val)), 1)

    max_h = max(hardness_map.values()) if hardness_map else 0.0
    min_acceptable = target_hardness - 20.0

    if max_h < min_acceptable:
        return {
            "topic_name": display_name,
            "problem_ids": [],
            "target_hardness": target_hardness,
            "effective_rating": effective_rating,
            "max_available_hardness": round(max_h, 1),
            "too_hard": True,
            "message": (
                f'No problems in "{display_name}" are at a high enough difficulty '
                f'(target ~{round(target_hardness)}, hardest available is {round(max_h)}). '
                f'Try lowering the slider or choosing a harder topic.'
            ),
        }

    window_low = target_hardness - 25.0
    window_high = target_hardness + 25.0
    eligible = [
        pid for pid in candidate_ids
        if window_low <= hardness_map.get(pid, 50.0) <= window_high
    ]
    if not eligible:
        eligible = [
            pid for pid in candidate_ids
            if hardness_map.get(pid, 50.0) >= min_acceptable
        ]

    unseen = sorted(
        [pid for pid in eligible if pid not in seen_ids],
        key=lambda pid: abs(hardness_map.get(pid, 50.0) - target_hardness),
    )
    seen = sorted(
        [pid for pid in eligible if pid in seen_ids],
        key=lambda pid: abs(hardness_map.get(pid, 50.0) - target_hardness),
    )
    ordered = (unseen + seen)[:limit]
    return {
        "topic_name": display_name,
        "problem_ids": ordered,
        "target_hardness": target_hardness,
        "effective_rating": effective_rating,
        "max_available_hardness": round(max_h, 1),
        "too_hard": False,
        "message": None,
    }
