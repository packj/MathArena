"""Unit tests for Phase 4 Math Tree backend and routes."""

import unittest
import sqlalchemy

from math_tree import (
    build_math_tree_data,
    compute_user_adaptive_colors,
    fetch_problems_for_topic,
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
                    "(1, 'geom_circles', 1), "
                    "(2, 'geom_circles', 1), "
                    "(3, 'geom_circles', 1), "
                    "(4, 'alg_quadratics', 1)"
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
            self.assertEqual(geom["accuracy"], 0.5)
            # Weighted score: (100*1.0 + 20*0.0) / 120 = 0.8333
            self.assertAlmostEqual(geom["weighted_score"], 0.8333, places=4)

            circles = next(c for c in geom["children"] if c["id"] == "geom_circles")
            self.assertEqual(circles["attempts"], 2)
            self.assertAlmostEqual(circles["weighted_score"], 0.8333, places=4)

            # Unseen problem 3 should come before seen problems 1 and 2
            name, pids = fetch_problems_for_topic(conn, "geom_circles", username="alice")
            self.assertEqual(name, "Circles, Arcs & Tangents")
            self.assertEqual(pids[0], 3)
            self.assertEqual(set(pids), {1, 2, 3})

            # Non-existent user results table should not crash
            empty_tree = build_math_tree_data(conn, "bob")
            self.assertEqual(empty_tree["total_attempts"], 0)
            self.assertTrue(all(t["fill_color"] == "#111318" for t in empty_tree["topics"]))


if __name__ == "__main__":
    unittest.main()
