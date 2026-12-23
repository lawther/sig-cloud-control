from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from sig_cloud_control._encryption import encrypt_password
from sig_cloud_control.client import APIError, AuthenticationError, SigCloudClient, SigCloudError, StationError
from sig_cloud_control.models import (
    ActiveCommandState,
    Config,
    InactiveCommandState,
    OperationMode,
    Region,
)


@pytest.fixture
def config() -> Config:
    # 'MDEyMzQ1Njc4OWFiY2RlZg==' is exactly 16 bytes decoded
    return Config(
        username="test@example.com",
        password_encoded="MDEyMzQ1Njc4OWFiY2RlZg==",
        station_id=12345,
        region=Region.AUS,
    )


@pytest.fixture
def client(config: Config) -> SigCloudClient:
    return SigCloudClient(config)


def test_encrypt_password() -> None:
    password = "Sigen12345!"
    expected = "rV6FkNoIMt8nyDRbAUH/aw=="
    assert encrypt_password(password) == expected


@pytest.mark.asyncio
async def test_set_mode_station_id_unknown(client: SigCloudClient) -> None:
    client.access_token = "fake_token"
    client.station_id = None
    with pytest.raises(SigCloudError, match=r"Station ID unknown. Login may have failed to retrieve it."):
        await client.charge_battery(60)


@pytest.mark.asyncio
async def test_set_mode_not_logged_in(client: SigCloudClient) -> None:
    client.access_token = None
    with pytest.raises(SigCloudError, match=r"Not logged in. Call login\(\) first."):
        await client.charge_battery(60)


@pytest.mark.asyncio
async def test_login_success(client: SigCloudClient) -> None:
    # Mock response for login
    # We use MagicMock for the response because json() and raise_for_status() are sync in httpx
    mock_response = MagicMock(spec=httpx.Response)
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "access_token": "fake_token",
        "token_type": "bearer",
        "expires_in": 3600,
    }

    with (
        patch.object(httpx.AsyncClient, "post", new_callable=AsyncMock, return_value=mock_response) as mock_post,
        patch("sig_cloud_control.client.core.save_cache", new_callable=AsyncMock),
        patch("sig_cloud_control.client.core.load_cache", new_callable=AsyncMock, return_value=None),
    ):
        await client.login()

        assert client.access_token == "fake_token"
        assert client.client.headers["authorization"] == "bearer fake_token"

        # Verify the call
        _args, kwargs = mock_post.call_args
        assert kwargs["data"]["username"] == "test@example.com"
        assert kwargs["data"]["password"] == "MDEyMzQ1Njc4OWFiY2RlZg=="


@pytest.mark.asyncio
async def test_start_mode_calls_cancel_first(client: SigCloudClient) -> None:
    client.access_token = "fake_token"
    client.client.headers["authorization"] = "bearer fake_token"

    # Mock the PUT response
    with patch.object(httpx.AsyncClient, "put", new_callable=AsyncMock, return_value=_mode_response()) as mock_put:
        await client.charge_battery(60, power_kw=2.5)

        # Should have 2 PUT calls: one for cancel, one for charge
        expected_call_count = 2
        assert mock_put.call_count == expected_call_count

        # First call should be cancel (enable=False)
        _cancel_args, cancel_kwargs = mock_put.call_args_list[0]
        cancel_data = cancel_kwargs["json"]
        assert cancel_data["enable"] is False
        assert cancel_data["mode"] == OperationMode.CANCEL.value
        assert cancel_data["duration"] == ""
        assert cancel_data["powerLimitation"] == ""

        # Second call should be charge (enable=True)
        _charge_args, charge_kwargs = mock_put.call_args_list[1]
        charge_data = charge_kwargs["json"]
        assert charge_data["enable"] is True
        assert charge_data["mode"] == OperationMode.CHARGE.value
        assert charge_data["duration"] == "60"
        assert charge_data["powerLimitation"] == "2.5"


@pytest.mark.asyncio
async def test_invalid_duration_raises_error(client: SigCloudClient) -> None:
    client.access_token = "fake_token"
    with pytest.raises(SigCloudError, match="Duration must be between 1 and 1440"):
        await client.charge_battery(0)

    with pytest.raises(SigCloudError, match="Duration must be between 1 and 1440"):
        await client.charge_battery(1441)


@pytest.mark.asyncio
async def test_login_failure(client: SigCloudClient) -> None:
    # Mock response for failed login (e.g., 401 Unauthorized)
    mock_response = MagicMock(spec=httpx.Response)
    mock_response.status_code = 401
    mock_response.text = "Unauthorized"

    with (
        patch.object(httpx.AsyncClient, "post", new_callable=AsyncMock, return_value=mock_response),
        patch("sig_cloud_control.client.core.load_cache", new_callable=AsyncMock, return_value=None),
        pytest.raises(SigCloudError, match="Login failed with status 401: Unauthorized"),
    ):
        await client.login()


@pytest.mark.asyncio
async def test_login_invalid_json_payload(client: SigCloudClient) -> None:
    # Mock response for login with 200 OK but invalid JSON payload
    mock_response = MagicMock(spec=httpx.Response)
    mock_response.status_code = 200
    mock_response.json.side_effect = ValueError("Invalid JSON")
    mock_response.text = "invalid_json_here"

    with (
        patch.object(httpx.AsyncClient, "post", new_callable=AsyncMock, return_value=mock_response),
        patch("sig_cloud_control.client.core.load_cache", new_callable=AsyncMock, return_value=None),
        pytest.raises(SigCloudError, match="Unexpected error parsing login response"),
    ):
        await client.login()


@pytest.mark.asyncio
async def test_cache_disabled(config: Config) -> None:
    client = SigCloudClient(config, cache_path=None)
    assert client.cache_path is None

    with patch("sig_cloud_control.client.core.load_cache") as mock_load:
        assert await client.try_login_from_cache() is False
        mock_load.assert_not_called()

    mock_response = MagicMock(spec=httpx.Response)
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "access_token": "fake_token",
        "token_type": "bearer",
        "expires_in": 3600,
    }

    with (
        patch("sig_cloud_control.client.core.save_cache") as mock_save,
        patch.object(httpx.AsyncClient, "post", new_callable=AsyncMock, return_value=mock_response),
    ):
        await client.login()
        # save_cache should still be called (it handles the None path internally)
        mock_save.assert_called_once()


def test_get_login_payload_no_password() -> None:
    # Use model_construct to bypass Pydantic validation (skips the password requirement)
    config = Config.model_construct(username="test@example.com", region=Region.AUS)
    client = SigCloudClient(config)
    with pytest.raises(SigCloudError, match="Neither password nor password_encoded provided"):
        client.get_login_payload()


def test_client_urls_and_headers_use_region() -> None:
    # Verify that a non-AUS region flows through to all URLs and headers
    eu_config = Config(
        username="test@example.com",
        password_encoded="MDEyMzQ1Njc4OWFiY2RlZg==",
        region=Region.EU,
    )
    client = SigCloudClient(eu_config)

    assert "api-eu" in client.auth_url
    assert "api-eu" in client.manual_mode_url
    assert "api-eu" in client.station_info_url
    assert client.client.headers["client-server"] == "eu"
    assert "app-eu" in client.client.headers["origin"]
    assert "app-eu" in client.client.headers["referer"]


_MODE_ACCEPTED = '{"code": 0, "msg": "success"}'
_MODE_REFUSED = '{"code": 1, "msg": "refused", "data": null}'


def _mode_response(body: str = _MODE_ACCEPTED) -> httpx.Response:
    return httpx.Response(200, text=body, request=httpx.Request("PUT", "https://example.test"))


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("response", "message"),
    [
        # The API refuses a command inside an HTTP 200, so the status alone proves nothing
        (_mode_response(_MODE_REFUSED), r"rejected.*refused \(code 1\)"),
        # Anything that is not a recognisable success must not be reported as one
        (_mode_response("{}"), "Unreadable response"),
        (_mode_response("not json"), "Unreadable response"),
    ],
)
async def test_rejected_mode_command_raises(client: SigCloudClient, response: httpx.Response, message: str) -> None:
    client.access_token = "fake_token"

    with (
        patch.object(httpx.AsyncClient, "put", new_callable=AsyncMock, return_value=response),
        pytest.raises(APIError, match=message),
    ):
        await client.cancel_self_control()


@pytest.mark.asyncio
async def test_rejected_start_command_raises(client: SigCloudClient) -> None:
    client.access_token = "fake_token"
    # The preceding cancel is accepted and only the command itself is refused
    responses = [_mode_response(), _mode_response(_MODE_REFUSED)]

    with (
        patch.object(httpx.AsyncClient, "put", new_callable=AsyncMock, side_effect=responses),
        pytest.raises(APIError, match="rejected the CHARGE command"),
    ):
        await client.charge_battery(60)


def _state_response(*, enable: bool, mode: str, end_time: datetime) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "code": 0,
            "msg": "success",
            # The API sends the epoch seconds as a string
            "data": {"enable": enable, "mode": mode, "endTime": str(int(end_time.timestamp()))},
        },
        request=httpx.Request("GET", "https://example.test"),
    )


@pytest.mark.asyncio
async def test_get_command_state_active(client: SigCloudClient) -> None:
    client.access_token = "fake_token"
    # Whole seconds, because that is the API's resolution
    end_time = (datetime.now(UTC) + timedelta(hours=1)).replace(microsecond=0)
    response = _state_response(enable=True, mode="2", end_time=end_time)

    with patch.object(httpx.AsyncClient, "get", new_callable=AsyncMock, return_value=response) as mock_get:
        state = await client.get_command_state()

    assert state == ActiveCommandState(mode=OperationMode.HOLD, end_time=end_time)
    assert mock_get.call_args.args[0].endswith("/instant/manunal/12345")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("enable", "offset"),
    [
        # A stopped command keeps its mode and a future end time
        (False, timedelta(hours=1)),
        # An expired command that is still flagged as enabled
        (True, timedelta(hours=-1)),
    ],
)
async def test_get_command_state_inactive(client: SigCloudClient, *, enable: bool, offset: timedelta) -> None:
    client.access_token = "fake_token"
    response = _state_response(enable=enable, mode="2", end_time=datetime.now(UTC) + offset)

    with patch.object(httpx.AsyncClient, "get", new_callable=AsyncMock, return_value=response):
        assert await client.get_command_state() == InactiveCommandState()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(500, request=httpx.Request("GET", "https://example.test")),
        httpx.Response(200, text="not json", request=httpx.Request("GET", "https://example.test")),
        httpx.Response(200, json={"code": 1}, request=httpx.Request("GET", "https://example.test")),
    ],
)
async def test_get_command_state_bad_response(client: SigCloudClient, response: httpx.Response) -> None:
    client.access_token = "fake_token"

    with (
        patch.object(httpx.AsyncClient, "get", new_callable=AsyncMock, return_value=response),
        pytest.raises(APIError),
    ):
        await client.get_command_state()


@pytest.mark.asyncio
async def test_get_command_state_preconditions(client: SigCloudClient) -> None:
    with pytest.raises(SigCloudError, match="Not logged in"):
        await client.get_command_state()

    client.access_token = "fake_token"
    client.station_id = None
    with pytest.raises(StationError):
        await client.get_command_state()


@pytest.mark.asyncio
async def test_login_rejected_credentials(config: Config, caplog: pytest.LogCaptureFixture) -> None:
    client = SigCloudClient(config, cache_path=None)
    # A wrong password is reported inside an HTTP 200
    response = httpx.Response(200, json={"code": 11003, "msg": "authentication failed", "data": None})

    with (
        patch.object(httpx.AsyncClient, "post", new_callable=AsyncMock, return_value=response),
        pytest.raises(AuthenticationError, match=r"^Login failed: authentication failed \(code 11003\)"),
    ):
        await client.login()

    # Anything logged at this level reaches the CLI user's terminal as a traceback or duplicate message
    assert not [r for r in caplog.records if r.levelname in {"WARNING", "ERROR"}]
