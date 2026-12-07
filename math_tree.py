"""Math Tree topic taxonomy, user-adaptive color/brightness scoring, and topic practice queries."""

import colorsys
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import sqlalchemy

DEFAULT_TREE_PATH = Path(__file__).resolve().parent / "topic_tree.json"
VOLUME_SATURATION_CAP = 30


def load_topic_tree_config(tree_path: Path = DEFAULT_TREE_PATH) -> Dict[str, Any]:
    """Load topic_tree.json and build lookup maps."""
    data = json.loads(Path(tree_path).read_text(encoding="utf-8"))
    by_id: Dict[str, Dict[str, Any]] = {}
    db_cls_to_id: Dict[str, str] = {}
    subtopic_to_parent: Dict[str, str] = {}

    for cat in data.get("topics", []):
        cid = cat["id"]
        by_id[cid] = cat
        db_cls_to_id[cat["db_classification"]] = cid
        for child in cat.get("children", []):
            sid = child["id"]
            by_id[sid] = child
            subtopic_to_parent[sid] = cid

    return {
        "raw": data,
        "by_id": by_id,
        "db_cls_to_id": db_cls_to_id,
        "subtopic_to_parent": subtopic_to_parent,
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
        sat = 45.0 + 40.0 * vol_curved   # 45% -> 85%
        val = 34.0 + 51.0 * vol_curved   # 34% -> 85%

        n["hue"] = round(hue, 1)
        n["fill_color"] = hsv_to_hex(hue, sat, val)
        n["border_color"] = hsv_to_hex(hue, min(95.0, sat + 8.0), min(98.0, val + 14.0))


def _finalize_node_stats(
    node_meta: Dict[str, Any],
    items: List[Tuple[float, float]],
    level: int,
) -> Dict[str, Any]:
    """Compute aggregate stats from (outcome, weight) pairs for a topic node."""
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

    total_weight = sum(w for _, w in items)
    weighted_sum = sum(y * w for y, w in items)
    raw_sum = sum(y for y, _ in items)
    solved = sum(1 for y, _ in items if y >= 0.5)

    return {
        "id": node_meta["id"],
        "name": node_meta.get("display_name") or node_meta.get("name"),
        "description": node_meta.get("description", ""),
        "db_classification": node_meta.get("db_classification"),
        "level": level,
        "attempts": attempts,
        "solved": solved,
        "accuracy": round(raw_sum / attempts, 4),
        "weighted_score": round(weighted_sum / total_weight, 4) if total_weight > 0 else 0.0,
        "avg_hardness": round(total_weight / attempts, 1),
    }


def build_math_tree_data(
    conn,
    username: str,
    tree_path: Path = DEFAULT_TREE_PATH,
) -> Dict[str, Any]:
    """
    Build the full 2-level Math Tree payload for `username` with user-adaptive colors.
    """
    cfg = load_topic_tree_config(tree_path)
    raw_tree = cfg["raw"]
    db_cls_to_id = cfg["db_cls_to_id"]
    sub_to_parent = cfg["subtopic_to_parent"]

    l1_items: Dict[str, List[Tuple[float, float]]] = {cat["id"]: [] for cat in raw_tree["topics"]}
    l2_items: Dict[str, List[Tuple[float, float]]] = {}
    for cat in raw_tree["topics"]:
        for child in cat.get("children", []):
            l2_items[child["id"]] = []

    tbl_name = f"results_{username}"
    inspector = sqlalchemy.inspect(conn)
    has_results = inspector.has_table(tbl_name)
    has_problem_topics = inspector.has_table("problem_topics")

    if has_results:
        # Check whether problems has hardness/initial_hardness columns (handles minimal test schemas)
        prob_cols = {c["name"] for c in inspector.get_columns("problems")} if inspector.has_table("problems") else set()
        if "hardness" in prob_cols and "initial_hardness" in prob_cols:
            h_expr = "COALESCE(p.hardness, p.initial_hardness, 50.0)"
        else:
            h_expr = "50.0"

        rows = conn.execute(
            sqlalchemy.text(
                f"SELECT r.problem_id, r.result, p.classification, {h_expr} AS weight "
                f"FROM `{tbl_name}` r "
                "LEFT JOIN problems p ON r.problem_id = p.id"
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

        for pid, res_code, cls_val, weight in rows:
            outcome = _score_to_outcome(res_code)
            if outcome is None:
                continue
            w = max(1.0, float(weight or 50.0))
            pid_int = int(pid) if pid is not None else None
            subtopics = topic_map.get(pid_int, []) if pid_int is not None else []

            # Level 1 attribution: prefer problems.classification, fallback to parent of primary subtopic
            l1_id = db_cls_to_id.get((cls_val or "").strip())
            if not l1_id and subtopics:
                l1_id = sub_to_parent.get(subtopics[0])
            if l1_id and l1_id in l1_items:
                l1_items[l1_id].append((outcome, w))

            # Level 2 attribution from problem_topics
            for sid in subtopics:
                if sid in l2_items:
                    l2_items[sid].append((outcome, w))

    l1_counts: Dict[str, int] = {cat["id"]: 0 for cat in raw_tree["topics"]}
    l2_counts: Dict[str, int] = {}
    for cat in raw_tree["topics"]:
        for child in cat.get("children", []):
            l2_counts[child["id"]] = 0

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

    if has_problem_topics:
        pt_count_rows = conn.execute(
            sqlalchemy.text(
                "SELECT topic_id, COUNT(*) FROM problem_topics GROUP BY topic_id"
            )
        ).fetchall()
        for tid, cnt in pt_count_rows:
            if tid in l2_counts:
                l2_counts[tid] = int(cnt or 0)

    # Build Level 1 nodes & compute user-adaptive colors across Level 1
    l1_nodes: List[Dict[str, Any]] = []
    for cat in raw_tree["topics"]:
        node = _finalize_node_stats(cat, l1_items[cat["id"]], level=1)
        node["problem_count"] = l1_counts.get(cat["id"], 0)
        child_nodes = []
        for child in cat.get("children", []):
            c_node = _finalize_node_stats(child, l2_items[child["id"]], level=2)
            c_node["problem_count"] = l2_counts.get(child["id"], 0)
            child_nodes.append(c_node)
        compute_user_adaptive_colors(child_nodes)
        node["children"] = child_nodes
        l1_nodes.append(node)

    compute_user_adaptive_colors(l1_nodes)

    total_attempts = sum(n["attempts"] for n in l1_nodes)
    return {
        "username": username,
        "total_attempts": total_attempts,
        "volume_cap": VOLUME_SATURATION_CAP,
        "topics": l1_nodes,
    }


def fetch_problems_for_topic(
    conn,
    topic_id: str,
    username: Optional[str] = None,
    limit: int = 50,
    tree_path: Path = DEFAULT_TREE_PATH,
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

    seen_ids = set()
    if username:
        tbl_name = f"results_{username}"
        if inspector.has_table(tbl_name):
            seen_rows = conn.execute(
                sqlalchemy.text(f"SELECT DISTINCT problem_id FROM `{tbl_name}`")
            ).fetchall()
            seen_ids = {int(r[0]) for r in seen_rows if r[0] is not None}

    candidate_ids: List[int] = []
    if "db_classification" in meta:
        # Level 1 category
        db_cls = meta["db_classification"]
        child_ids = [c["id"] for c in meta.get("children", [])]
        if has_pt and child_ids:
            rows = conn.execute(
                sqlalchemy.text(
                    "SELECT DISTINCT p.id FROM problems p "
                    "LEFT JOIN problem_topics pt ON p.id = pt.problem_id "
                    "WHERE p.classification = :cls OR pt.topic_id IN :tids "
                    "ORDER BY p.id ASC"
                ).bindparams(sqlalchemy.bindparam("tids", expanding=True)),
                {"cls": db_cls, "tids": child_ids},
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
        # Level 2 subtopic
        if has_pt:
            rows = conn.execute(
                sqlalchemy.text(
                    "SELECT pt.problem_id FROM problem_topics pt "
                    "WHERE pt.topic_id = :tid "
                    "ORDER BY pt.is_primary DESC, pt.problem_id ASC"
                ),
                {"tid": topic_id},
            ).fetchall()
            candidate_ids = [int(r[0]) for r in rows]

        # Fallback to parent classification if subtopic has no tagged problems yet
        if not candidate_ids:
            parent_id = cfg["subtopic_to_parent"].get(topic_id)
            parent_meta = cfg["by_id"].get(parent_id) if parent_id else None
            if parent_meta and "db_classification" in parent_meta:
                rows = conn.execute(
                    sqlalchemy.text(
                        "SELECT id FROM problems WHERE classification = :cls ORDER BY id ASC"
                    ),
                    {"cls": parent_meta["db_classification"]},
                ).fetchall()
                candidate_ids = [int(r[0]) for r in rows]

    unseen = [pid for pid in candidate_ids if pid not in seen_ids]
    seen = [pid for pid in candidate_ids if pid in seen_ids]
    ordered = (unseen + seen)[:limit]
    return display_name, ordered
