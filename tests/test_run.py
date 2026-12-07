from __future__ import annotations

import subprocess

import pytest


def test_run_cli_no_arg_error():
    args = [
        "sweagent",
    ]
    output = subprocess.run(args, check=False, capture_output=True)
    print(output.stdout.decode())
    print(output.stderr.decode())
    assert output.returncode in [1, 2]
    assert "run-batch" in output.stdout.decode()
    assert "run-replay" in output.stdout.decode()
    assert "run" in output.stdout.decode()


def test_run_cli_main_help():
    args = [
        "sweagent",
        "--help",
    ]
    output = subprocess.run(args, check=True, capture_output=True)
    assert "run-batch" in output.stdout.decode()
    assert "run-replay" in output.stdout.decode()
    assert "run" in output.stdout.decode()


def test_run_cli_subcommand_help():
    args = [
        "sweagent",
        "run",
        "--help",
    ]
    output = subprocess.run(args, check=True, capture_output=True)
    assert "--config" in output.stdout.decode()


def test_run_cli_run_api_is_not_a_command():
    """`run-api` was removed with the web UI (#1190) because `sweagent.api`
    no longer exists. The CLI must reject it instead of importing the
    nonexistent module (issue #1602: hard ModuleNotFoundError)."""
    from sweagent.run.run import get_cli

    cli = get_cli()
    with pytest.raises(SystemExit) as exc_info:
        cli.parse_args(["run-api"])
    assert exc_info.value.code != 0
