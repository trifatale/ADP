"""Configuration management using Pydantic Settings."""

from __future__ import annotations

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from sakila.exceptions import ConfigurationError


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database Configuration
    database_url: str = Field(
        ...,
        description="PostgreSQL connection string",
        examples=["postgresql://sakila:sakila@localhost:5432/sakila"],
    )

    # OpenAI Configuration (either standard or Azure)
    openai_api_key: SecretStr | None = Field(
        None,
        description="OpenAI API key for standard OpenAI",
    )
    azure_openai_endpoint: str | None = Field(
        None,
        description="Azure OpenAI endpoint URL",
    )
    azure_openai_api_key: SecretStr | None = Field(
        None,
        description="Azure OpenAI API key",
    )
    azure_openai_deployment: str | None = Field(
        None,
        description="Azure OpenAI deployment name",
    )

    # Application Settings
    log_level: str = Field(
        "INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)",
    )
    max_query_results: int = Field(
        100,
        gt=0,
        le=1000,
        description="Maximum number of query results to return",
    )
    query_timeout_seconds: int = Field(
        30,
        gt=0,
        le=300,
        description="Query timeout in seconds",
    )

    # Database Pool Configuration
    db_pool_min_size: int = Field(
        2,
        gt=0,
        description="Minimum number of database connections in pool",
    )
    db_pool_max_size: int = Field(
        10,
        gt=0,
        description="Maximum number of database connections in pool",
    )

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level is one of the standard levels."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ConfigurationError(
                f"Invalid log level: {v}. Must be one of {', '.join(valid_levels)}",
                details={"valid_levels": ", ".join(valid_levels)},
            )
        return v_upper

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        """Validate database URL format."""
        if not v.startswith(("postgresql://", "postgres://")):
            raise ConfigurationError(
                "Database URL must start with 'postgresql://' or 'postgres://'",
                details={"provided": v[:20] + "..."},
            )
        return v

    def validate_llm_config(self) -> None:
        """Validate that either OpenAI or Azure OpenAI configuration is provided."""
        has_openai = self.openai_api_key is not None
        has_azure = all(
            [
                self.azure_openai_endpoint,
                self.azure_openai_api_key,
                self.azure_openai_deployment,
            ]
        )

        if not has_openai and not has_azure:
            raise ConfigurationError(
                "Either OPENAI_API_KEY or all Azure OpenAI settings "
                "(AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_DEPLOYMENT) must be provided",
                details={
                    "missing_standard": "OPENAI_API_KEY" if not has_openai else "",
                    "missing_azure": "Azure settings incomplete" if not has_azure else "",
                },
            )

    def __repr__(self) -> str:
        """Repr without exposing secrets."""
        return (
            f"Settings(database_url='{self._mask_url(self.database_url)}', "
            f"log_level='{self.log_level}', "
            f"llm_provider='{'Azure' if self.azure_openai_endpoint else 'OpenAI'}')"
        )

    @staticmethod
    def _mask_url(url: str) -> str:
        """Mask sensitive parts of database URL."""
        if "@" in url:
            parts = url.split("@")
            if "://" in parts[0]:
                protocol_and_creds = parts[0].split("://")
                return f"{protocol_and_creds[0]}://***@{parts[1]}"
        return url


# Global settings instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get or create the global settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()  # type: ignore[call-arg]
        _settings.validate_llm_config()
    return _settings


def reset_settings() -> None:
    """Reset settings (mainly for testing)."""
    global _settings
    _settings = None
