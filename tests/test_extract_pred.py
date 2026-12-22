from __future__ import annotations

import json
from pathlib import Path

import pytest

from sweagent.run.extract_pred import run_from_cli


def test_extract_pred_requires_submission(tmp_path: Path):
    traj = tmp_path / "instance" / "run.traj"
    traj.parent.mkdir()
    traj.write_text(json.dumps({"info": {}}))
    with pytest.raises(ValueError, match="info.submission"):
        run_from_cli([str(traj)])
