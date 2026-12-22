from __future__ import annotations

import json
from pathlib import Path

import pytest

from sweagent.run.merge_predictions import merge_predictions


def test_merge_predictions_requires_instance_id(tmp_path: Path):
    pred = tmp_path / "missing.pred"
    pred.write_text(json.dumps({"model_patch": "diff"}))
    with pytest.raises(ValueError, match="instance_id"):
        merge_predictions([tmp_path], tmp_path / "preds.json")
