import json
from pathlib import Path

import pytest

from sweagent.agent.history_processors import (
    ClosedWindowHistoryProcessor,
    LastNObservations,
    TagToolCallObservations,
)
from sweagent.types import History


def get_history(traj_path: Path):
    return json.loads((traj_path).read_text())["history"]


def count_elided_observations(history: History):
    return len([entry for entry in history if "Old environment output" in entry["content"]])


@pytest.fixture
def test_history(test_trajectories_path: Path):
    return get_history(
        test_trajectories_path
        / "gpt4__swe-agent-test-repo__default_from_url__t-0.00__p-0.95__c-3.00__install-1/6e44b9__sweagenttestrepo-1c2844.traj"
    )


def test_last_n_observations(test_history: History):
    processor = LastNObservations(n=3)
    new_history = processor(test_history)
    total_observations = len([entry for entry in test_history if entry["message_type"] == "observation"])
    # extra -1 because instance template is kept
    expected_elided_observations = total_observations - 3 - 1
    assert count_elided_observations(new_history) == expected_elided_observations


def test_add_tag_to_edits(test_history: History):
    processor = TagToolCallObservations(tags={"test"}, function_names={"edit"})
    new_history = processor(test_history)
    for entry in new_history:
        if entry.get("action", "").startswith("edit "):  # type: ignore
            assert entry.get("tags") == ["test"], entry


def test_closed_window_keeps_numbered_lines_without_file_header():
    processor = ClosedWindowHistoryProcessor()
    history: History = [
        {"role": "user", "content": "1: first\n2: second\n", "message_type": "observation"},
    ]
    new_history = processor(history)
    assert new_history == history


def test_closed_window_replaces_outdated_window():
    processor = ClosedWindowHistoryProcessor()
    old_window = "[File: /repo/foo.py (10 lines total)]\n1: alpha\n2: beta\n(8 more lines below)"
    non_file_numbered = "1: grep match one\n2: grep match two"
    other_file_window = "[File: /repo/bar.py (5 lines total)]\n1: bar one\n2: bar two\n"
    latest_window = "[File: /repo/foo.py (10 lines total)]\n3: gamma\n4: delta\n(6 more lines below)"
    history: History = [
        {"role": "user", "content": old_window, "message_type": "observation"},
        {"role": "assistant", "content": "Checking matches", "message_type": "action"},
        {"role": "user", "content": non_file_numbered, "message_type": "observation"},
        {"role": "user", "content": other_file_window, "message_type": "observation"},
        {"role": "user", "content": latest_window, "message_type": "observation"},
    ]
    new_history = processor(history)
    assert len(new_history) == len(history)
    assert new_history[0]["content"] == (
        "[File: /repo/foo.py (10 lines total)]\nOutdated window with 2 lines omitted...\n(8 more lines below)"
    )
    assert new_history[1] == history[1]
    assert new_history[2] == history[2]
    assert new_history[3] == history[3]
    assert new_history[4] == history[4]
