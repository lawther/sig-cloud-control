import asyncio
import os
from pathlib import Path
from typing import override

import httpx
import tomli_w
import typer
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource

from sig_cloud_control._encryption import encrypt_password
from sig_cloud_control.client import SigCloudClient, SigCloudError
from sig_cloud_control.models import Config, Region, SettingsSources


class _EnteredConfig(Config):
    """Config built only from what was typed, so SIGEN_* variables cannot stand in during the check."""

    @classmethod
    @override
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> SettingsSources:
        # The typed values fill the environment slot too, leaving no way for the environment in.
        return SettingsSources(env=init_settings, init=init_settings)


async def _check_login(config: Config) -> None:
    async with SigCloudClient(config, cache_path=None) as client:
        await client.login(use_cache=False)


def perform_setup(config_path: Path) -> None:
    """Interactively prompt for credentials and save to file."""
    typer.echo(f"Setting up new configuration at '{config_path}'...")
    username = typer.prompt("Sigen Cloud login name (eg. user@example.com)")
    password = typer.prompt("Sigen Cloud Password", hide_input=True)
    _region_labels: dict[Region, str] = {
        Region.AUS: "Australia / New Zealand",
        Region.APAC: "Asia-Pacific",
        Region.EU: "Europe",
        Region.CN: "China",
        Region.US: "United States",
    }
    _regions = list(Region)
    typer.echo("Select your region (check your Sigenergy app Settings->System Settings->About):")
    for i, r in enumerate(_regions, 1):
        typer.echo(f"  {i}. {r.value:<6} {_region_labels[r]}")
    while True:
        _choice = typer.prompt(f"Region [1-{len(_regions)}]", type=int)
        if 1 <= _choice <= len(_regions):
            region = _regions[_choice - 1]
            break
        typer.secho(f"Please enter a number between 1 and {len(_regions)}.", fg=typer.colors.RED)
    station_id_str = typer.prompt("Station ID (optional, press Enter to skip)", default="")

    password_encoded = encrypt_password(password)

    station_id = int(station_id_str) if station_id_str.strip().isdigit() else None

    config_data: dict[str, object] = {
        "username": username,
        "password_encoded": password_encoded,
        "region": region.value,
    }
    if station_id:
        config_data["station_id"] = station_id

    typer.echo("Checking your login...")
    try:
        asyncio.run(_check_login(_EnteredConfig.model_validate(config_data)))
    except (SigCloudError, httpx.HTTPError, ValueError) as e:
        typer.secho(f"❌ {e}", fg=typer.colors.RED, err=True)
        typer.secho("Nothing was saved.", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from e

    config_path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(config_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        tomli_w.dump(config_data, f)

    typer.secho("✔︎  ", fg=typer.colors.GREEN, bold=True, nl=False)
    typer.secho(f"Success! Configuration saved to {config_path}", fg=typer.colors.GREEN)
    typer.echo("Note: The saved password can be decoded, so protect this file as you would the password itself.")
