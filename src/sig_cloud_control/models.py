import base64
from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum, StrEnum
from typing import Any, Final, Literal, NamedTuple, Self, override

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_serializer,
    field_validator,
    model_validator,
)
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

PASSWORD_LEN_BYTES: Final[int] = 16
MAX_DURATION_MINS: Final[int] = 1440
MAX_POWER_LIMIT_KW: Final[float] = 100.0


class StationInfo(BaseModel):
    """Station identification information."""

    station_id: int = Field(alias="stationId", gt=0)


class StationInfoResponse(BaseModel):
    """Response containing station information."""

    code: int
    data: StationInfo


class Region(StrEnum):
    AUS = "aus"
    APAC = "apac"
    EU = "eu"
    CN = "cn"
    US = "us"


class SettingsSources(NamedTuple):
    """Pydantic settings sources in precedence order."""

    env: PydanticBaseSettingsSource
    init: PydanticBaseSettingsSource


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        strict=True,
        env_prefix="SIGEN_",
        case_sensitive=False,
    )

    username: EmailStr
    """The user's Sigen Cloud email address."""

    password: str | None = None
    """The user's plaintext password (will be encoded automatically)."""

    password_encoded: str | None = None
    """The password as Sigen Cloud expects it at login. It can be decoded, so it is as sensitive as the password."""

    station_id: int | None = Field(default=None, gt=0)
    """Optional station ID. Must be positive if provided."""

    region: Region
    """The Sigen Cloud regional data centre to connect to."""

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
        # Environment variables take precedence over init kwargs (file data).
        return SettingsSources(env=env_settings, init=init_settings)

    @field_validator("region", mode="before")
    @classmethod
    def validate_region(cls, v: Any) -> Any:  # noqa: ANN401
        """Coerce string to Region enum if needed."""
        if isinstance(v, str):
            try:
                return Region(v)
            except ValueError:
                return v
        return v

    @model_validator(mode="after")
    def validate_password_source(self) -> Self:
        if self.password is None and self.password_encoded is None:
            raise ValueError("Either 'password' or 'password_encoded' must be provided")
        return self

    @field_validator("password_encoded")
    @classmethod
    def validate_password_encoded(cls, v: str | None) -> str | None:
        if v is None:
            return None
        try:
            decoded = base64.b64decode(v, validate=True)
        except ValueError as e:
            raise ValueError("password_encoded must be a valid base64 string") from e
        if len(decoded) == 0 or len(decoded) % PASSWORD_LEN_BYTES != 0:
            raise ValueError(
                f"Decoded password length ({len(decoded)}) must be a positive multiple of {PASSWORD_LEN_BYTES}"
            )
        return v


class LoginResponse(BaseModel):
    """Standard OAuth 2.0 Access Token Response (RFC 6749, Section 5.1)."""

    access_token: str
    """The access token issued by the authorisation server."""

    refresh_token: str | None = None
    """The refresh token, which can be used to obtain new access tokens."""

    token_type: str
    """The type of the token issued, e.g., 'bearer'."""

    expires_in_secs: int = Field(alias="expires_in")
    """The lifetime in seconds of the access token."""

    @model_validator(mode="before")
    @classmethod
    def unwrap_envelope(cls, v: Any) -> Any:  # noqa: ANN401
        """Handle both direct and wrapped responses."""
        if isinstance(v, dict) and "data" in v and isinstance(v["data"], dict) and "access_token" in v["data"]:
            return v["data"]
        return v


class APIErrorResponse(BaseModel):
    """Envelope the API returns, with HTTP 200, when it rejects a request."""

    code: int
    msg: str
    data: None


class APICode(IntEnum):
    """Result codes in the API's response envelope."""

    SUCCESS = 0


class SetModeResponse(BaseModel):
    """The API reports a refused mode command with HTTP 200 and a non-success code."""

    code: int
    msg: str


class TokenCache(BaseModel):
    access_token: str
    expires_at: float  # Absolute timestamp
    station_id: int | None = Field(default=None, gt=0)


class OperationMode(StrEnum):
    CHARGE = "0"
    DISCHARGE = "1"
    HOLD = "2"
    SELF_CONSUMPTION = "3"
    CANCEL = ""


@dataclass(frozen=True)
class ActiveCommandState:
    """A manual command that is currently running."""

    mode: OperationMode
    end_time: datetime
    """When the command expires (timezone-aware, UTC)."""


@dataclass(frozen=True)
class InactiveCommandState:
    """No manual command is running."""


CommandState = ActiveCommandState | InactiveCommandState


class ActiveCommandData(BaseModel):
    enable: Literal[True]
    mode: Literal[
        OperationMode.CHARGE,
        OperationMode.DISCHARGE,
        OperationMode.HOLD,
        OperationMode.SELF_CONSUMPTION,
    ]
    end_time_epoch_secs: int = Field(alias="endTime")


class InactiveCommandData(BaseModel):
    """The API keeps the last command's mode and end time once it stops, so neither is read."""

    enable: Literal[False]


class CommandStateResponse(BaseModel):
    code: Literal[0]
    data: ActiveCommandData | InactiveCommandData


class SetModeRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    mode: OperationMode
    station_id: int = Field(validation_alias="stationId", serialization_alias="stationId", gt=0)
    duration: int | None = None
    power_limitation: float | None = Field(
        default=None, validation_alias="powerLimitation", serialization_alias="powerLimitation"
    )
    enable: bool = False

    @field_serializer("duration", "power_limitation")
    def serialise_to_str(self, v: float | None) -> str:
        return str(v) if v is not None else ""

    @model_validator(mode="after")
    def validate_duration_and_power(self) -> Self:
        self.enable = self.mode != OperationMode.CANCEL

        match self.mode:
            case OperationMode.CANCEL:
                if self.duration is not None or self.power_limitation is not None:
                    raise ValueError("duration and power_limitation must be null/None when mode is CANCEL")

            case OperationMode.CHARGE | OperationMode.DISCHARGE:
                self._validate_duration()
                if self.power_limitation is not None:
                    if self.power_limitation <= 0:
                        raise ValueError("power_limitation must be a positive number (> 0)")
                    if self.power_limitation > MAX_POWER_LIMIT_KW:
                        msg = (
                            f"power_limitation {self.power_limitation} kW "
                            f"exceeds sanity limit of {MAX_POWER_LIMIT_KW} kW"
                        )
                        raise ValueError(msg)

            case OperationMode.HOLD | OperationMode.SELF_CONSUMPTION:
                self._validate_duration()
                if self.power_limitation is not None:
                    raise ValueError(f"power_limitation is not supported for mode {self.mode.name}")
        return self

    def _validate_duration(self) -> None:
        """Shared helper to validate mandatory duration."""
        if self.duration is None:
            raise ValueError(f"duration is required for mode {self.mode.name}")
        if not (1 <= self.duration <= MAX_DURATION_MINS):
            raise ValueError(f"duration must be between 1 and {MAX_DURATION_MINS} minutes")
