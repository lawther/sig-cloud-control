import asyncio
import logging
import sys
from datetime import UTC, datetime, timedelta
from typing import assert_never

import typer
from rich.console import Console

from sig_cloud_control.client import SigCloudClient, SigCloudError
from sig_cloud_control.models import (
    ActiveCommandState,
    CommandState,
    Config,
    InactiveCommandState,
    OperationMode,
)

from .config import _resolve_config_path, load_config

console = Console()

_SECONDS_PER_MINUTE = 60


def _configure_logging(*, verbose: bool) -> None:
    if verbose:
        logging.basicConfig(
            level=logging.DEBUG,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            stream=sys.stderr,
        )


def _mode_label(mode: OperationMode) -> str:
    match mode:
        case OperationMode.CHARGE:
            return "Charge"
        case OperationMode.DISCHARGE:
            return "Discharge"
        case OperationMode.HOLD:
            return "Hold"
        case OperationMode.SELF_CONSUMPTION:
            return "Self-consumption"
        case OperationMode.CANCEL:
            return "Cancel"
        case _:
            assert_never(mode)


def _describe_command_state(state: CommandState, now: datetime) -> str:
    match state:
        case ActiveCommandState(mode=mode, end_time=end_time):
            remaining_secs = (end_time - now) // timedelta(seconds=1)
            mins, secs = divmod(max(remaining_secs, 0), _SECONDS_PER_MINUTE)
            return f"{_mode_label(mode)}, {mins}:{secs:02d} remaining"
        case InactiveCommandState():
            return "No active command"
        case _:
            assert_never(state)


async def show_command_state(config: Config, *, verbose: bool = False) -> None:
    """Print the running manual command and its time remaining."""
    _configure_logging(verbose=verbose)

    async with SigCloudClient(config) as client:
        await client.login()
        state = await client.get_command_state()

    typer.echo(_describe_command_state(state, datetime.now(UTC)))


async def execute_action(
    config: Config,
    action: str,
    duration: int = 0,
    power: float | None = None,
    *,
    verbose: bool = False,
) -> None:
    """Internal helper to run the async client logic."""
    _configure_logging(verbose=verbose)

    async with SigCloudClient(config) as client:
        typer.echo("Logging in to Sigen Cloud...")
        await client.login()

        with console.status(f"Executing '{action}' action...", spinner="dots"):
            if action == "charge":
                await client.charge_battery(duration, power)
            elif action == "discharge":
                await client.discharge_battery(duration, power)
            elif action == "hold":
                await client.hold_battery(duration)
            elif action == "self-consumption":
                await client.self_consumption(duration)
            elif action == "cancel":
                await client.cancel_self_control()

    console.print(f"[bold green]✔︎  [/bold green]Executing '{action}' action... [bold green]Done.[/bold green]")


def _run_command_action(
    action: str,
    duration: int = 0,
    power: float | None = None,
    config: str | None = None,
    *,
    verbose: bool = False,
) -> None:
    """Internal helper to load config and run an action."""
    conf = load_config(_resolve_config_path(config))
    try:
        asyncio.run(execute_action(conf, action, duration, power, verbose=verbose))
    except SigCloudError as e:
        typer.secho(f"❌ Sigen API Error: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from e


def _run_command_state(config: str | None = None, *, verbose: bool = False) -> None:
    """Internal helper to load config and show the command state."""
    conf = load_config(_resolve_config_path(config))
    try:
        asyncio.run(show_command_state(conf, verbose=verbose))
    except SigCloudError as e:
        typer.secho(f"❌ Sigen API Error: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from e
