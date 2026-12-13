from __future__ import annotations

import json
import subprocess

import pytest
from swerex.deployment.config import DockerDeploymentConfig, DummyDeploymentConfig

from sweagent.run.run_replay import RunReplay, RunReplayConfig


@pytest.fixture
def rr_config(swe_agent_test_repo_traj, tmp_path, swe_agent_test_repo_clone):
    return RunReplayConfig(
        traj_path=swe_agent_test_repo_traj,
        deployment=DockerDeploymentConfig(image="python:3.11"),
        output_dir=tmp_path,
    )


def test_replay(rr_config):
    rr = RunReplay.from_config(rr_config, _catch_errors=False, _require_zero_exit_code=True)
    rr.main()


def test_replay_skips_demonstration_assistant_messages(swe_agent_test_repo_traj, tmp_path, monkeypatch):
    trajectory = json.loads(swe_agent_test_repo_traj.read_text())
    first_action = next(item for item in trajectory["history"] if item["role"] == "assistant")
    trajectory["history"].insert(0, {**first_action, "content": "Example action", "is_demo": True})
    trajectory_path = tmp_path / "with_demo.traj"
    trajectory_path.write_text(json.dumps(trajectory))
    monkeypatch.setattr("tempfile.tempdir", str(tmp_path))
    replay = RunReplay.from_config(
        RunReplayConfig(
            traj_path=trajectory_path,
            deployment=DummyDeploymentConfig(),
            output_dir=tmp_path,
        ),
    )

    replay._create_actions_file()
    response = replay._get_agent().model.query([])
    assert response == {"message": first_action["content"], "tool_calls": first_action["tool_calls"]}


def test_run_cli_help():
    args = [
        "sweagent",
        "run-replay",
        "--help",
    ]
    output = subprocess.run(args, capture_output=True)
    assert output.returncode == 0
    assert "Replay a trajectory file" in output.stdout.decode()
