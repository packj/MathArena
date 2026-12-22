"""Unit tests for Phase 4 Math Tree backend and routes."""

import unittest
import sqlalchemy

from math_tree import (
    FOUNDATIONAL_TOPIC_IDS,
    build_foundational_tree,
    get_chapter_sprint_topic_prevalence,
    build_math_tree_data,
    compute_recency_weighted_stats,
    compute_topic_effective_rating,
    compute_user_adaptive_colors,
    fetch_problems_for_topic,
    fetch_problems_for_topic_customized,
    get_user_lesson_ratings,
    render_lesson_markdown,
    set_user_lesson_rating,
    slider_to_hardness_offset,
)


class TestMathTree(unittest.TestCase):
    def test_user_adaptive_colors_and_volume(self):
        nodes = [
            {"id": "a", "attempts": 0, "weighted_score": None},
            {"id": "b", "attempts": 5, "weighted_score": 0.30},
            {"id": "c", "attempts": 30, "weighted_score": 0.90},
        ]
        compute_user_adaptive_colors(nodes)

        self.assertEqual(nodes[0]["fill_color"], "#111318")
        self.assertIsNone(nodes[0]["hue"])
        # Lowest attempted -> hue 0 (red), highest attempted -> hue 120 (green)
        self.assertEqual(nodes[1]["hue"], 0.0)
        self.assertEqual(nodes[2]["hue"], 120.0)

        # Uniformly exceptional (>0.85) stays all green
        high_nodes = [
            {"id": "x", "attempts": 20, "weighted_score": 0.88},
            {"id": "y", "attempts": 20, "weighted_score": 0.94},
        ]
        compute_user_adaptive_colors(high_nodes)
        self.assertGreaterEqual(high_nodes[0]["hue"], 90.0)
        self.assertEqual(high_nodes[1]["hue"], 120.0)

        # Similar strong scores don't stretch down to red
        close_nodes = [
            {"id": "p", "attempts": 20, "weighted_score": 0.74},
            {"id": "q", "attempts": 20, "weighted_score": 0.80},
        ]
        compute_user_adaptive_colors(close_nodes)
        self.assertGreaterEqual(close_nodes[0]["hue"], 85.0)
        self.assertEqual(close_nodes[1]["hue"], 120.0)

        # Uniformly dismal (<0.25) stays in red range
        low_nodes = [
            {"id": "x", "attempts": 20, "weighted_score": 0.05},
            {"id": "y", "attempts": 20, "weighted_score": 0.20},
        ]
        compute_user_adaptive_colors(low_nodes)
        self.assertEqual(low_nodes[0]["hue"], 0.0)
        self.assertLessEqual(low_nodes[1]["hue"], 40.0)

    def test_build_math_tree_and_topic_practice(self):
        engine = sqlalchemy.create_engine("sqlite:///:memory:")
        with engine.begin() as conn:
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problems ("
                    "id INTEGER PRIMARY KEY, classification TEXT, "
                    "initial_hardness REAL, hardness REAL)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problem_topics ("
                    "problem_id INTEGER, topic_id TEXT, is_primary BOOLEAN)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE results_alice ("
                    "id INTEGER PRIMARY KEY, problem_id INTEGER, result INTEGER)"
                )
            )
            # Geometry problems: id 1 (hard=100, solved=2), id 2 (hard=20, wrong=0), id 3 (unseen)
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO problems VALUES "
                    "(1, 'Geometry', 100.0, 100.0), "
                    "(2, 'Geometry', 20.0, 20.0), "
                    "(3, 'Geometry', 50.0, 50.0), "
                    "(4, 'Algebra', 40.0, 40.0)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO problem_topics VALUES "
                    "(1, 'geom_circ_arcs_sectors', 1), "
                    "(2, 'geom_circ_arcs_sectors', 1), "
                    "(3, 'geom_circ_arcs_sectors', 1), "
                    "(4, 'alg_quad_solving', 1)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO results_alice VALUES (1, 1, 2), (2, 2, 0)"
                )
            )

        with engine.connect() as conn:
            tree = build_math_tree_data(conn, "alice")
            self.assertEqual(tree["total_attempts"], 2)
            geom = next(t for t in tree["topics"] if t["id"] == "geometry")
            self.assertEqual(geom["attempts"], 2)
            # Recency-weighted (decay=0.93):
            # accuracy = 0.93 / (0.93 + 1.0) = 0.4819
            # weighted_score = (0.93*100*1.0 + 1.0*20*0.0) / (0.93*100 + 20) = 93 / 113 = 0.8230
            self.assertAlmostEqual(geom["accuracy"], 0.4819, places=4)
            self.assertAlmostEqual(geom["weighted_score"], 0.8230, places=4)

            circles = next(c for c in geom["children"] if c["id"] == "geom_circles")
            self.assertEqual(circles["attempts"], 2)
            self.assertAlmostEqual(circles["weighted_score"], 0.8230, places=4)

            arcs = next(c for c in circles["children"] if c["id"] == "geom_circ_arcs_sectors")
            self.assertEqual(arcs["attempts"], 2)

            # Unseen problem 3 should come before seen problems 1 and 2 (both at L2 parent & L3 leaf)
            name, pids = fetch_problems_for_topic(conn, "geom_circles", username="alice")
            self.assertEqual(name, "Circles")
            self.assertEqual(pids[0], 3)
            self.assertEqual(set(pids), {1, 2, 3})

            leaf_name, leaf_pids = fetch_problems_for_topic(conn, "geom_circ_arcs_sectors", username="alice")
            self.assertEqual(leaf_name, "Circumference, Arc Length & Sector Area")
            self.assertEqual(leaf_pids[0], 3)

            # Non-existent user results table should not crash
            empty_tree = build_math_tree_data(conn, "bob")
            self.assertEqual(empty_tree["total_attempts"], 0)
            self.assertTrue(all(t["fill_color"] == "#111318" for t in empty_tree["topics"]))

    def test_slider_offset_and_topic_effective_rating(self):
        from ratings import expected_score
        self.assertAlmostEqual(expected_score(100.0, 100.0 + slider_to_hardness_offset(0)), 0.95, places=6)
        self.assertAlmostEqual(expected_score(100.0, 100.0 + slider_to_hardness_offset(50)), 0.575, places=6)
        self.assertAlmostEqual(expected_score(100.0, 100.0 + slider_to_hardness_offset(100)), 0.20, places=6)

        # Zero attempts -> equals global rating
        self.assertEqual(compute_topic_effective_rating(100.0, 0, None, None), 100.0)
        # Strong performance at same hardness -> higher topic rating
        strong = compute_topic_effective_rating(100.0, 15, 0.90, 100.0)
        self.assertGreater(strong, 100.0)
        # Weak performance at same hardness -> lower topic rating
        weak = compute_topic_effective_rating(100.0, 15, 0.15, 100.0)
        self.assertLess(weak, 100.0)

    def test_customized_topic_practice_selection_and_too_hard(self):
        engine = sqlalchemy.create_engine("sqlite:///:memory:")
        with engine.begin() as conn:
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, "
                    "rating REAL, rating_attempts INTEGER, assessment_completed BOOLEAN)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problems (id INTEGER PRIMARY KEY, classification TEXT, "
                    "initial_hardness REAL, hardness REAL)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problem_topics (problem_id INTEGER, topic_id TEXT, is_primary BOOLEAN)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE results_pro (id INTEGER PRIMARY KEY, problem_id INTEGER, result INTEGER)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO users VALUES (1, 'pro', 140.0, 30, 1)"
                )
            )
            # Arithmetic problems are all relatively easy (15..55)
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO problems VALUES "
                    "(1, 'Arithmetic', 15.0, 15.0), "
                    "(2, 'Arithmetic', 35.0, 35.0), "
                    "(3, 'Arithmetic', 55.0, 55.0), "
                    "(4, 'Algebra', 100.0, 100.0), "
                    "(5, 'Algebra', 150.0, 150.0), "
                    "(6, 'Algebra', 165.0, 165.0)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO results_pro VALUES (1, 4, 2)"
                )
            )

        with engine.connect() as conn:
            # High-rated user on easy Arithmetic at "Learn" (50) -> no problems high enough
            res_arith = fetch_problems_for_topic_customized(
                conn, "arithmetic", username="pro", slider_val=50.0
            )
            self.assertTrue(res_arith["too_hard"])
            self.assertEqual(res_arith["problem_ids"], [])
            self.assertIn("high enough difficulty", res_arith["message"])

            # High-rated user on Algebra at "Learn" (50) -> picks unseen ~150-165 problems
            res_alg = fetch_problems_for_topic_customized(
                conn, "algebra", username="pro", slider_val=50.0
            )
            self.assertFalse(res_alg["too_hard"])
            self.assertGreater(len(res_alg["problem_ids"]), 0)
            self.assertIn(res_alg["problem_ids"][0], {5, 6})

            # Lowering slider to "Feel Good" (0) on Arithmetic -> 140 - 63.94 = 76.1, still > 55 + 20
            res_arith_easy = fetch_problems_for_topic_customized(
                conn, "arithmetic", username="pro", slider_val=0.0
            )
            self.assertTrue(res_arith_easy["too_hard"])

            # For a 50-rated user (no users row -> default 50) at "Learn" (50) on Arithmetic -> ~43.4, picks 35
            res_default = fetch_problems_for_topic_customized(
                conn, "arithmetic", username="newbie", slider_val=50.0
            )
            self.assertFalse(res_default["too_hard"])
            self.assertEqual(res_default["problem_ids"][0], 2)

    def test_recency_weighted_stats_window_and_decay(self):
        # 25 old wrong attempts (ignored beyond 30-attempt window) + 30 recent right attempts
        items = [(0.0, 50.0)] * 25 + [(1.0, 80.0)] * 30
        acc, w_score, avg_h = compute_recency_weighted_stats(items)
        self.assertEqual(acc, 1.0)
        self.assertEqual(w_score, 1.0)
        self.assertEqual(avg_h, 80.0)

        # Within 30 attempts, newer attempts carry more weight (decay=0.93)
        mixed = [(0.0, 50.0), (1.0, 50.0)]
        acc_m, w_m, avg_m = compute_recency_weighted_stats(mixed)
        self.assertAlmostEqual(acc_m, 1.0 / 1.93, places=4)
        self.assertAlmostEqual(w_m, 1.0 / 1.93, places=4)
        self.assertEqual(avg_m, 50.0)

    def test_render_lesson_markdown_links(self):
        html_out = render_lesson_markdown(
            "- [Circles](/math_tree/lesson/geom_circles) and [Bad](javascript:alert(1))"
        )
        self.assertIn('<a href="/math_tree/lesson/geom_circles">Circles</a>', html_out)
        self.assertNotIn('href="javascript:', html_out)

    def test_build_foundational_tree_pruning(self):
        pruned = build_foundational_tree()
        found_ids = set()
        non_found_leaves = set()

        def _walk(nodes):
            for n in nodes:
                if not n["children"]:
                    if n["is_foundational"]:
                        found_ids.add(n["id"])
                    else:
                        non_found_leaves.add(n["id"])
                else:
                    _walk(n["children"])

        _walk(pruned)
        self.assertEqual(found_ids, set(FOUNDATIONAL_TOPIC_IDS))
        self.assertEqual(len(found_ids), 27)
        self.assertEqual(non_found_leaves, set())

    def test_get_chapter_sprint_topic_prevalence(self):
        engine = sqlalchemy.create_engine("sqlite:///:memory:")
        with engine.begin() as conn:
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problems ("
                    "id INTEGER PRIMARY KEY, year TEXT, question_number INTEGER, format TEXT, level TEXT, "
                    "classification TEXT, initial_hardness REAL, hardness REAL)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problem_topics ("
                    "problem_id INTEGER, topic_id TEXT, is_primary BOOLEAN)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE results_alice ("
                    "id INTEGER PRIMARY KEY, problem_id INTEGER, result INTEGER)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE lesson_understanding_ratings ("
                    "username TEXT, topic_id TEXT, rating INTEGER)"
                )
            )
            # Included: 2010+ chapter sprint Q1-20 (ids 1, 2, 3)
            # Excluded: 2009 chapter sprint (id 4), 2020 state sprint (id 5),
            #           2020 chapter target (id 6), 2024 chapter sprint Q21 (id 7)
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO problems VALUES "
                    "(1, '2010', 1, 'sprint', 'chapter', 'Algebra', 50.0, 50.0), "
                    "(2, '2015', 15, 'Sprint', 'Chapter', 'Arithmetic', 50.0, 50.0), "
                    "(3, '2024', 20, 'sprint', 'chapter', 'Arithmetic', 50.0, 50.0), "
                    "(4, '2009', 5, 'sprint', 'chapter', 'Algebra', 50.0, 50.0), "
                    "(5, '2020', 5, 'sprint', 'state', 'Algebra', 50.0, 50.0), "
                    "(6, '2020', 5, 'target', 'chapter', 'Algebra', 50.0, 50.0), "
                    "(7, '2024', 21, 'sprint', 'chapter', 'Algebra', 50.0, 50.0)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO problem_topics VALUES "
                    "(1, 'alg_single_linear', 1), "
                    "(1, 'arith_simple_ratios', 0), "
                    "(2, 'alg_single_linear', 0), "
                    "(2, 'arith_frac_ops', 1), "
                    "(3, 'arith_simple_ratios', 1), "
                    "(4, 'alg_single_linear', 1), "
                    "(5, 'alg_single_linear', 1), "
                    "(6, 'alg_single_linear', 1), "
                    "(7, 'alg_single_linear', 1)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO results_alice VALUES (1, 1, 1), (2, 2, 0)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO lesson_understanding_ratings VALUES ('alice', 'alg_single_linear', 4)"
                )
            )
            result = get_chapter_sprint_topic_prevalence(
                conn, min_year=2010, max_question_number=20, username="alice"
            )

        self.assertEqual(result["problem_count"], 3)
        self.assertEqual(result["primary_tags"], 3)
        self.assertEqual(result["secondary_tags"], 2)
        self.assertEqual(result["total_tags"], 5)

        by_id = {t["id"]: t for t in result["topics"]}
        # Tie on total_count=2 broken by primary_count (arith_simple_ratios has 1 prim vs alg_single_linear 1 prim -> alphabetical)
        top_two = [t["id"] for t in result["topics"][:2]]
        self.assertEqual(set(top_two), {"alg_single_linear", "arith_simple_ratios"})
        self.assertEqual(by_id["alg_single_linear"]["total_count"], 2)
        self.assertEqual(by_id["alg_single_linear"]["primary_count"], 1)
        self.assertEqual(by_id["alg_single_linear"]["secondary_count"], 1)
        self.assertAlmostEqual(by_id["alg_single_linear"]["pct_of_problems"], 200.0 / 3.0)
        self.assertEqual(by_id["alg_single_linear"]["understanding_rating"], 4)
        self.assertEqual(by_id["alg_single_linear"]["attempts"], 2)
        self.assertIsNotNone(by_id["alg_single_linear"]["weighted_score"])
        self.assertIsNone(by_id["arith_frac_ops"]["understanding_rating"])
        # Both alg_single_linear and arith_simple_ratios have total_count=2;
        # alg_single_linear has lower weighted score (~0.24 vs 0.50), so it is recommended.
        self.assertIsNotNone(result["recommended_topic"])
        self.assertEqual(result["recommended_topic"]["id"], "alg_single_linear")
        self.assertIn("reason", result["recommended_topic"])
        self.assertEqual(result["topics"][2]["id"], "arith_frac_ops")
        self.assertEqual(result["topics"][2]["total_count"], 1)
        self.assertEqual(result["topics"][2]["primary_count"], 1)
        self.assertEqual(result["topics"][2]["secondary_count"], 0)
        # Zero-count leaves are still included at the end
        self.assertEqual(result["topics"][-1]["total_count"], 0)

    def test_parent_weighted_score_bounded_by_children(self):
        engine = sqlalchemy.create_engine("sqlite:///:memory:")
        with engine.begin() as conn:
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problems ("
                    "id INTEGER PRIMARY KEY, classification TEXT, "
                    "initial_hardness REAL, hardness REAL)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problem_topics ("
                    "problem_id INTEGER, topic_id TEXT, is_primary BOOLEAN)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE results_alice ("
                    "id INTEGER PRIMARY KEY, problem_id INTEGER, result INTEGER)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO problems VALUES "
                    "(1, 'Algebra', 50.0, 50.0), "
                    "(2, 'Algebra', 50.0, 50.0)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO problem_topics VALUES "
                    "(1, 'alg_single_linear', 1), "
                    "(2, 'alg_quad_solving', 1)"
                )
            )
            # 25 right in leaf 1, 25 right in leaf 2, then 5 wrong in leaf 1, 5 wrong in leaf 2.
            # Each leaf's last 30 has 25 right + 5 wrong (~0.671), whereas the last 30 overall
            # in Algebra has only 20 right + 10 wrong (~0.459).
            attempts = (
                [(1, 2)] * 25
                + [(2, 2)] * 25
                + [(1, 0)] * 5
                + [(2, 0)] * 5
            )
            for idx, (pid, res) in enumerate(attempts, start=1):
                conn.execute(
                    sqlalchemy.text("INSERT INTO results_alice VALUES (:id, :pid, :res)"),
                    {"id": idx, "pid": pid, "res": res},
                )

        with engine.connect() as conn:
            tree = build_math_tree_data(conn, "alice")
            alg = next(t for t in tree["topics"] if t["id"] == "algebra")
            attempted_children = [c for c in alg["children"] if c["weighted_score"] is not None]
            self.assertEqual(len(attempted_children), 2)
            min_child = min(c["weighted_score"] for c in attempted_children)
            max_child = max(c["weighted_score"] for c in attempted_children)
            self.assertGreaterEqual(alg["weighted_score"], min_child)
            self.assertLessEqual(alg["weighted_score"], max_child)
            self.assertGreater(alg["weighted_score"], 0.65)

    def test_lesson_understanding_ratings(self):
        engine = sqlalchemy.create_engine("sqlite:///:memory:")
        with engine.begin() as conn:
            self.assertEqual(get_user_lesson_ratings(conn, "alice"), {})
            self.assertEqual(set_user_lesson_rating(conn, "alice", "algebra", 2), 2)
            self.assertEqual(set_user_lesson_rating(conn, "alice", "alg_single_linear", 5), 5)
            self.assertEqual(set_user_lesson_rating(conn, "alice", "algebra", 4), 4)
            with self.assertRaises(ValueError):
                set_user_lesson_rating(conn, "alice", "algebra", 6)
            with self.assertRaises(ValueError):
                set_user_lesson_rating(conn, "alice", "algebra", 0)

        with engine.connect() as conn:
            ratings = get_user_lesson_ratings(conn, "alice")
            self.assertEqual(ratings, {"algebra": 4, "alg_single_linear": 5})
            tree = build_math_tree_data(conn, "alice")
            self.assertEqual(tree["rated_lessons_count"], 2)
            alg = next(t for t in tree["topics"] if t["id"] == "algebra")
            self.assertEqual(alg["understanding_rating"], 4)
            geom = next(t for t in tree["topics"] if t["id"] == "geometry")
            self.assertIsNone(geom["understanding_rating"])


if __name__ == "__main__":
    unittest.main()
