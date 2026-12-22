from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

from sig_cloud_control.cli_app import app
from sig_cloud_control.cli_app.actions import _describe_command_state
from sig_cloud_control.models import (
    ActiveCommandState,
    CommandState,
    InactiveCommandState,
    OperationMode,
)

runner = CliRunner()

MOCK_DURATION = 30
MOCK_POWER = 5.0


def test_cli_help_loads() -> None:
    # Smoke test: verifies all CLI dependencies (typer, tomli_w, etc.) are importable
    # and the app initialises without error. Regression for missing cli dependencies.
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0


def test_charge_command() -> None:
    with (
        patch("sig_cloud_control.cli_app.actions.load_config") as mock_load,
        patch("sig_cloud_control.cli_app.actions.execute_action", new_callable=AsyncMock) as mock_execute,
    ):
        mock_load.return_value = MagicMock()

        result = runner.invoke(app, ["charge", str(MOCK_DURATION), "--power", str(MOCK_POWER)])

        assert result.exit_code == 0
        # load_config is called once with whatever path was resolved
        mock_load.assert_called_once()
        mock_execute.assert_called_once()
        # The positional order is config, action, duration, power; verbose is keyword-only.
        args, kwargs = mock_execute.call_args
        assert args[1] == "charge"
        assert args[2] == MOCK_DURATION
        assert args[3] == MOCK_POWER
        assert kwargs["verbose"] is False  # verbose default


def test_hold_rejects_power_option() -> None:
    # --power is not a valid option for hold; rate limiting is not supported for this mode
    result = runner.invoke(app, ["hold", "60", "--power", "3.0"])
    assert result.exit_code != 0


def test_self_consumption_rejects_power_option() -> None:
    # --power is not a valid option for self-consumption; rate limiting is not supported for this mode
    result = runner.invoke(app, ["self-consumption", "60", "--power", "3.0"])
    assert result.exit_code != 0


_NOW = datetime(2026, 12, 22, 4, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    ("state", "expected"),
    [
        (
            ActiveCommandState(OperationMode.HOLD, _NOW + timedelta(minutes=25, seconds=22)),
            "Hold, 25:22 remaining",
        ),
        # Durations over an hour stay in minutes, as the app shows them
        (
            ActiveCommandState(OperationMode.CHARGE, _NOW + timedelta(minutes=90, seconds=5)),
            "Charge, 90:05 remaining",
        ),
        (InactiveCommandState(), "No active command"),
    ],
)
def test_describe_command_state(state: CommandState, expected: str) -> None:
    assert _describe_command_state(state, _NOW) == expected


def test_command_state_command() -> None:
    with (
        patch("sig_cloud_control.cli_app.actions.load_config") as mock_load,
        patch("sig_cloud_control.cli_app.actions.SigCloudClient") as mock_client_class,
    ):
        mock_load.return_value = MagicMock()
        client = AsyncMock()
        client.get_command_state.return_value = InactiveCommandState()
        mock_client_class.return_value.__aenter__.return_value = client

        result = runner.invoke(app, ["command-state"])

    assert result.exit_code == 0
    assert result.output == "No active command\n"
