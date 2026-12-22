from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from typer.testing import CliRunner

from sig_cloud_control.cli_app import app
from sig_cloud_control.client import AuthenticationError, SigCloudClient

runner = CliRunner()

# Username, password, region 1, no station ID
_ANSWERS = "test@example.com\nsecret\n1\n\n"


@pytest.mark.parametrize(
    "error",
    [AuthenticationError("Login failed: authentication failed"), httpx.ConnectError("no network")],
)
def test_setup_failed_login_writes_nothing(tmp_path: Path, error: Exception) -> None:
    config_path = tmp_path / "new" / "config.toml"

    with patch.object(SigCloudClient, "login", new_callable=AsyncMock, side_effect=error):
        result = runner.invoke(app, ["setup", "--config", str(config_path)], input=_ANSWERS)

    assert result.exit_code == 1
    assert str(error) in result.output
    # Not even the parent directory is created
    assert not config_path.parent.exists()


def test_setup_failed_login_keeps_existing_config(tmp_path: Path) -> None:
    config_path = tmp_path / "config.toml"
    config_path.write_text("original")

    with patch.object(SigCloudClient, "login", new_callable=AsyncMock, side_effect=AuthenticationError("no")):
        result = runner.invoke(app, ["setup", "--config", str(config_path)], input=_ANSWERS)

    assert result.exit_code == 1
    assert config_path.read_text() == "original"


def test_setup_successful_login_saves_config(tmp_path: Path) -> None:
    config_path = tmp_path / "config.toml"

    with patch.object(SigCloudClient, "login", new_callable=AsyncMock) as mock_login:
        result = runner.invoke(app, ["setup", "--config", str(config_path)], input=_ANSWERS)

    assert result.exit_code == 0
    # A cached token would let a wrong password pass
    mock_login.assert_awaited_once_with(use_cache=False)
    assert 'username = "test@example.com"' in config_path.read_text()
