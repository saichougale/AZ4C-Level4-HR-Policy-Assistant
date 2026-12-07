"""Additional handbook-grounded evaluation tests.

Run from the project root with:
    python -m pytest -v

These tests call the same answer(question) function as the sample tests.
"""
import json
from pathlib import Path

import pytest

from assistant import answer


DATASET = Path(__file__).resolve().parents[1] / "evaluation" / "evaluation_questions.json"
with DATASET.open(encoding="utf-8") as f:
    CASES = json.load(f)["questions"]


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["id"])
def test_handbook_evaluation_case(case):
    result = answer(case["question"])

    assert isinstance(result, dict)
    assert set(result) == {"answer", "section"}
    assert isinstance(result["answer"], str)
    assert len(result["answer"]) <= 800
    assert result["section"] == case["expected_section"]

    normalized_answer = " ".join(result["answer"].lower().split())
    for required_text in case["must_include"]:
        assert required_text.lower() in normalized_answer, (
            f"{case['id']} expected answer to contain {required_text!r}; "
            f"got: {result['answer']!r}"
        )
