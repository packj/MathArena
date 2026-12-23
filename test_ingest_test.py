from pathlib import Path
from unittest.mock import patch

import fitz
import pytest

import ingest_test


def _make_pdf(path: Path, page_texts: list[str]) -> Path:
    doc = fitz.open()
    for txt in page_texts:
        page = doc.new_page(width=400, height=400)
        page.insert_text((40, 60), txt)
    doc.save(str(path))
    doc.close()
    return path


def test_parse_page_spec_valid():
    assert ingest_test.parse_page_spec(None) is None
    assert ingest_test.parse_page_spec("") is None
    assert ingest_test.parse_page_spec("all") is None
    assert ingest_test.parse_page_spec("ALL") is None
    assert ingest_test.parse_page_spec("3") == [3]
    assert ingest_test.parse_page_spec("2-5") == [2, 3, 4, 5]
    assert ingest_test.parse_page_spec("1, 3, 5-7, 3") == [1, 3, 5, 6, 7]
    assert ingest_test.parse_page_spec("2-4", max_pages=6) == [2, 3, 4]


@pytest.mark.parametrize("bad", ["0", "5-2", "1-a", "foo", "2-"])
def test_parse_page_spec_invalid(bad):
    with pytest.raises(ValueError):
        ingest_test.parse_page_spec(bad)


def test_parse_page_spec_out_of_range():
    with pytest.raises(ValueError, match="out of range"):
        ingest_test.parse_page_spec("1,5", max_pages=4)


def test_detect_boxes_for_pdf_respects_explicit_pages(tmp_path: Path):
    pdf = _make_pdf(
        tmp_path / "test.pdf",
        [
            "Do not begin until you are instructed",  # cover (would be auto-skipped)
            "1. Problem on page 2",
            "2. Problem on page 3",
            "Solution: this is a solutions page",  # would be auto-skipped for answer
        ],
    )
    pages_dir = tmp_path / "pages"
    pages_dir.mkdir()

    fake_response = ({"page_type": "problems", "items": []}, {"promptTokenCount": 10, "candidatesTokenCount": 2, "totalTokenCount": 12})
    with patch("detect_boxes.call_gemini_vision", return_value=fake_response) as mock_call:
        entries, totals = ingest_test.detect_boxes_for_pdf(
            pdf,
            "problem",
            "amc",
            "",
            pages_dir,
            "fake-key",
            "gemini-2.5-flash",
            dpi=72,
            pad_px=4,
            detect_dpi=72,
            pages=[1, 3],
        )

    assert mock_call.call_count == 2
    assert [e["page_number"] for e in entries] == [1, 3]
    assert totals["pages_total"] == 4
    assert totals["pages_sent"] == 2
    assert (pages_dir / "problem_p01.png").exists()
    assert not (pages_dir / "problem_p02.png").exists()
    assert (pages_dir / "problem_p03.png").exists()


def test_detect_boxes_for_pdf_answer_explicit_page_not_skipped(tmp_path: Path):
    pdf = _make_pdf(
        tmp_path / "ans.pdf",
        [
            "1. Answer 42",
            "Solutions: 1. 42 because 6*7=42",
        ],
    )
    pages_dir = tmp_path / "pages"
    pages_dir.mkdir()

    fake_response = ({"page_type": "answers", "items": []}, {"totalTokenCount": 5})
    with patch("detect_boxes.call_gemini_vision", return_value=fake_response) as mock_call:
        entries, _ = ingest_test.detect_boxes_for_pdf(
            pdf,
            "answer",
            "amc",
            "",
            pages_dir,
            "fake-key",
            "gemini-2.5-flash",
            dpi=72,
            pad_px=4,
            detect_dpi=72,
            pages=[2],
        )

    assert mock_call.call_count == 1
    assert [e["page_number"] for e in entries] == [2]


def test_extract_solutions_from_pdf_respects_explicit_pages(tmp_path: Path):
    pdf = _make_pdf(
        tmp_path / "sols.pdf",
        ["Cover", "Problem 1", "Solution 1", "Solution 2"],
    )
    cache_path = tmp_path / "extracted_solutions.json"

    responses = [
        ({"items": [{"question_number": 1, "solution": "S1", "hint": "H1", "true_answer": "42"}]}, {}),
        ({"items": [{"question_number": 2, "solution": "S2", "hint": "H2", "true_answer": "7"}]}, {}),
    ]
    with patch("detect_boxes.call_gemini_vision", side_effect=responses) as mock_call:
        extracted = ingest_test.extract_solutions_from_pdf(
            pdf, "", "fake-key", "gemini-2.5-flash", detect_dpi=72, cache_path=cache_path, pages=[3, 4]
        )

    assert mock_call.call_count == 2
    assert sorted(extracted.keys()) == [1, 2]
    assert extracted[1]["solution"] == "S1"
    assert extracted[2]["true_answer"] == "7"
