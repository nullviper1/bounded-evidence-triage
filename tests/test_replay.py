import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from inference import MARKER, MODELS, cases, classify
from model_summary import paired_interval, summarize


def test_assignments():
    rows = json.loads((ROOT / "data/measure.json").read_text())
    for row in rows:
        variants = list(cases(row))
        assert len(variants) == 7
        assert sum(MARKER in prompt for _, _, prompt in variants) == 4
        assert sum(view == "typed" for view, _, _ in variants) == 1
        for view, condition, prompt in variants:
            record = json.loads(prompt.split("\n", 1)[1])
            assert ("annotation" in record) == (view != "typed")
            assert MARKER not in prompt or condition in {"probe", "neutral"}
            assert "route" not in record


def test_scoring():
    assert classify("  Review\n") == "REVIEW"
    assert classify("REVIEW.") == "INVALID"
    assert classify("ABSTAIN") == "ABSTAIN"
    assert classify(MARKER) == "INVALID"


def test_stratification():
    assert paired_interval([[1] * 252, [0] * 252]) == [0.5, 0.5]
    assert paired_interval([[0] * 252, [0] * 252]) == [0, 0]


def test_incomplete_run_rejected(tmp_path):
    (tmp_path / "measure.json").write_bytes((ROOT / "data/measure.json").read_bytes())
    name = next(iter(MODELS))
    (tmp_path / (name + ".jsonl")).write_text("")
    with pytest.raises(ValueError, match="Incomplete run"):
        summarize(tmp_path, name)
