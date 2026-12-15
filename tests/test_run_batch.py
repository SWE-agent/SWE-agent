import json
from pathlib import Path
from threading import Barrier
from unittest.mock import Mock

import pytest
import yaml

from sweagent.agent.agents import DefaultAgentConfig
from sweagent.agent.models import InstantEmptySubmitModelConfig
from sweagent.run.batch_instances import InstancesFromFile
from sweagent.run.hooks.abstract import RunHook
from sweagent.run.run import main
from sweagent.run.run_batch import RunBatch
from sweagent.types import AgentRunResult


def test_parallel_workers_save_their_own_replay_config(test_data_sources_path, tmp_path, monkeypatch):
    instances = InstancesFromFile(path=test_data_sources_path / "simple_instances_long.yaml", slice=":2")
    config = DefaultAgentConfig(model=InstantEmptySubmitModelConfig())
    ready = Barrier(2)

    def make_agent(_config):
        # Both workers have chosen their agent name before either writes a replay config.
        ready.wait(timeout=10)
        result = AgentRunResult(info={"exit_status": "submitted", "submission": "patch"}, trajectory=[])
        return Mock(run=Mock(return_value=result))

    monkeypatch.setattr("sweagent.run.run_batch.get_agent_from_config", make_agent)
    monkeypatch.setattr("sweagent.run.run_batch.SWEEnv.from_config", Mock(side_effect=lambda _: Mock()))

    batch = RunBatch(
        instances.get_instance_configs(),
        config,
        output_dir=tmp_path,
        hooks=[RunHook()],
        num_workers=2,
        random_delay_multiplier=0,
        raise_exceptions=True,
    )
    batch.main()

    for instance_id in ("1", "2"):
        replay_path = tmp_path / instance_id / f"{instance_id}.config.yaml"
        replay = json.loads(yaml.safe_load(replay_path.read_text()))
        assert replay["agent"]["name"] == instance_id
    assert config.name == "main"


@pytest.mark.slow
def test_expert_instances(test_data_sources_path: Path, tmp_path: Path):
    ds_path = test_data_sources_path / "expert_instances.yaml"
    assert ds_path.exists()
    cmd = [
        "run-batch",
        "--agent.model.name",
        "instant_empty_submit",
        "--instances.type",
        "expert_file",
        "--instances.path",
        str(ds_path),
        "--output_dir",
        str(tmp_path),
        "--raise_exceptions",
        "True",
    ]
    main(cmd)
    for _id in ["simple_test_problem", "simple_test_problem_2"]:
        assert (tmp_path / f"{_id}" / f"{_id}.traj").exists(), list(tmp_path.iterdir())


@pytest.mark.slow
def test_simple_instances(test_data_sources_path: Path, tmp_path: Path):
    ds_path = test_data_sources_path / "simple_instances.yaml"
    assert ds_path.exists()
    cmd = [
        "run-batch",
        "--agent.model.name",
        "instant_empty_submit",
        "--instances.path",
        str(ds_path),
        "--output_dir",
        str(tmp_path),
        "--raise_exceptions",
        "True",
    ]
    main(cmd)
    assert (tmp_path / "simple_test_problem" / "simple_test_problem.traj").exists(), list(tmp_path.iterdir())


def test_empty_instances_simple(test_data_sources_path: Path, tmp_path: Path):
    ds_path = test_data_sources_path / "simple_instances.yaml"
    assert ds_path.exists()
    cmd = [
        "run-batch",
        "--agent.model.name",
        "instant_empty_submit",
        "--instances.path",
        str(ds_path),
        "--output_dir",
        str(tmp_path),
        "--raise_exceptions",
        "True",
        "--instances.filter",
        "doesnotmatch",
    ]
    with pytest.raises(ValueError, match="No instances to run"):
        main(cmd)


def test_empty_instances_expert(test_data_sources_path: Path, tmp_path: Path):
    ds_path = test_data_sources_path / "expert_instances.yaml"
    assert ds_path.exists()
    cmd = [
        "run-batch",
        "--agent.model.name",
        "instant_empty_submit",
        "--instances.path",
        str(ds_path),
        "--instances.type",
        "expert_file",
        "--output_dir",
        str(tmp_path),
        "--raise_exceptions",
        "True",
        "--instances.filter",
        "doesnotmatch",
    ]
    with pytest.raises(ValueError, match="No instances to run"):
        main(cmd)


# This doesn't work because we need to retrieve environment variables from the environment
# in order to format our templates.
# def test_run_batch_swe_bench_instances(tmp_path: Path):
#     cmd = [
#         "run-batch",
#         "--agent.model.name",
#         "instant_empty_submit",
#         "--instances.subset",
#         "lite",
#         "--instances.split",
#         "test",
#         "--instances.slice",
#         "0:1",
#         "--output_dir",
#         str(tmp_path),
#         "--raise_exceptions",
#         "--instances.deployment.type",
#         "dummy",
#     ]
#     main(cmd)
