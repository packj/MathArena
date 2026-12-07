"""Unit tests for Phase 3 Topic Taxonomy & LLM Tagging pipeline."""

import json
import tempfile
import unittest
from pathlib import Path
import sqlalchemy

from tag_problems_vision import (
    load_topic_tree,
    validate_and_normalize_prediction,
    write_csv_and_review,
)
from apply_topic_tags import load_eligible_topic_rows, apply_rows_to_db


class TestTopicTaxonomyAndTagging(unittest.TestCase):
    def setUp(self):
        self.taxonomy = load_topic_tree()

    def test_topic_tree_structure(self):
        expected_cls = {
            "Arithmetic",
            "Algebra",
            "Number Theory",
            "Geometry",
            "Statistics",
            "Probability and Counting",
        }
        self.assertEqual(self.taxonomy["valid_classifications"], expected_cls)
        # All 6 categories have >= 5 subtopics, all unique IDs
        self.assertGreaterEqual(len(self.taxonomy["subtopic_to_parent"]), 30)
        for cat in self.taxonomy["raw"]["topics"]:
            self.assertGreaterEqual(len(cat["children"]), 5)

    def test_validate_and_normalize_prediction(self):
        # Valid prediction
        cls_v, subs, conf, _ = validate_and_normalize_prediction(
            {
                "classification": "Geometry",
                "subtopics": ["geom_circles", "geom_area_perimeter"],
                "confidence": "high",
                "notes": "Circle sector area",
            },
            self.taxonomy,
        )
        self.assertEqual(cls_v, "Geometry")
        self.assertEqual(subs, ["geom_circles", "geom_area_perimeter"])
        self.assertEqual(conf, "high")

        # Invalid classification inferred from valid subtopic
        cls_v2, subs2, conf2, _ = validate_and_normalize_prediction(
            {
                "classification": "Unknown",
                "subtopics": ["nt_primes_factorization", "bogus_id"],
                "confidence": "medium",
            },
            self.taxonomy,
        )
        self.assertEqual(cls_v2, "Number Theory")
        self.assertEqual(subs2, ["nt_primes_factorization"])
        self.assertEqual(conf2, "medium")

        # No valid subtopics -> confidence forced to low
        cls_v3, subs3, conf3, _ = validate_and_normalize_prediction(
            {"classification": "Algebra", "subtopics": ["bad"], "confidence": "high"},
            self.taxonomy,
        )
        self.assertEqual(subs3, [])
        self.assertEqual(conf3, "low")

    def test_csv_load_and_apply_to_db(self):
        engine = sqlalchemy.create_engine("sqlite:///:memory:")
        with engine.begin() as conn:
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problems (id INTEGER PRIMARY KEY, classification TEXT, subtopics TEXT)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problem_topics ("
                    "problem_id INTEGER, topic_id TEXT, is_primary BOOLEAN)"
                )
            )
            conn.execute(
                sqlalchemy.text("INSERT INTO problems (id, classification) VALUES (1, 'None')")
            )
            conn.execute(
                sqlalchemy.text("INSERT INTO problems (id, classification) VALUES (2, 'Geometry')")
            )

        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "topic_tags.csv"
            html_path = Path(tmpdir) / "review.html"
            records = {
                1: {
                    "problem_id": 1,
                    "question_ref": "Questions/q1.png",
                    "existing_classification": "None",
                    "predicted_classification": "Algebra",
                    "subtopics": ["alg_quadratics"],
                    "confidence": "high",
                    "notes": "Quadratic root problem",
                },
                2: {
                    "problem_id": 2,
                    "question_ref": "Questions/q2.png",
                    "existing_classification": "Geometry",
                    "predicted_classification": "Algebra",
                    "subtopics": ["geom_triangles_similarity", "geom_area_perimeter"],
                    "confidence": "medium",
                    "notes": "Similar triangles",
                },
            }
            write_csv_and_review(records, csv_path, html_path, self.taxonomy)
            self.assertTrue(html_path.exists())

            eligible_high, skipped_low, _ = load_eligible_topic_rows(csv_path, "high", self.taxonomy)
            self.assertEqual(len(eligible_high), 1)
            self.assertEqual(skipped_low, 1)

            eligible_med, _, _ = load_eligible_topic_rows(csv_path, "medium", self.taxonomy)
            self.assertEqual(len(eligible_med), 2)

            with engine.begin() as conn:
                stats = apply_rows_to_db(conn, eligible_med, overwrite_classification=False)
                self.assertEqual(stats["updated_subtopics"], 2)
                self.assertEqual(stats["updated_classification"], 1)  # Only id=1 was 'None'

                p1 = conn.execute(sqlalchemy.text("SELECT classification, subtopics FROM problems WHERE id=1")).fetchone()
                self.assertEqual(p1[0], "Algebra")
                self.assertEqual(json.loads(p1[1]), ["alg_quadratics"])

                p2 = conn.execute(sqlalchemy.text("SELECT classification, subtopics FROM problems WHERE id=2")).fetchone()
                self.assertEqual(p2[0], "Geometry")  # Preserved!
                self.assertEqual(json.loads(p2[1]), ["geom_triangles_similarity", "geom_area_perimeter"])

                pt_rows = conn.execute(
                    sqlalchemy.text("SELECT topic_id, is_primary FROM problem_topics WHERE problem_id=2 ORDER BY is_primary DESC")
                ).fetchall()
                self.assertEqual(len(pt_rows), 2)
                self.assertEqual(pt_rows[0][0], "geom_triangles_similarity")
                self.assertTrue(pt_rows[0][1])

    def test_apply_match_by_question_ref(self):
        engine = sqlalchemy.create_engine("sqlite:///:memory:")
        with engine.begin() as conn:
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problems (id INTEGER PRIMARY KEY, question_ref TEXT, classification TEXT, subtopics TEXT)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problem_topics (problem_id INTEGER, topic_id TEXT, is_primary BOOLEAN)"
                )
            )
            # Production ID is 999, whereas CSV problem_id is 1
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO problems (id, question_ref, classification) VALUES (999, 'Questions/q1.png', 'None')"
                )
            )

        eligible = [{
            "problem_id": 1,
            "question_ref": "Questions/q1.png",
            "classification": "Algebra",
            "subtopics": ["alg_quadratics"],
            "confidence": "high",
        }]
        with engine.begin() as conn:
            stats = apply_rows_to_db(conn, eligible, match_by="question_ref")
            self.assertEqual(stats["updated_subtopics"], 1)
            self.assertEqual(stats["not_found"], 0)
            pt = conn.execute(sqlalchemy.text("SELECT problem_id, topic_id FROM problem_topics")).fetchone()
            self.assertEqual(tuple(pt), (999, "alg_quadratics"))


if __name__ == "__main__":
    unittest.main()
