import os
from typing import Any, Dict, Optional
import yaml
from dataforge.core.exceptions import ConfigurationError

DEFAULT_CONFIG = {
    "log_level": "INFO",
    "log_format": "JSON",
    "database_url": "postgresql://postgres:password@localhost:5432/dataforge",
    "redis_url": "redis://localhost:6379/0",
    "ai_provider": "openai",
    "ai_api_key": "",
}


class ConfigManager:
    """Manages DataForge configurations, resolving defaults, config files, and env vars."""

    def __init__(self, config_path: Optional[str] = None) -> None:
        self.config_path = config_path or os.environ.get("DATAFORGE_CONFIG_PATH")
        self._config: Dict[str, Any] = DEFAULT_CONFIG.copy()
        self.load()

    def load(self) -> None:
        """Loads configuration in order of precedence: defaults -> file -> environment."""
        # 1. Start with defaults (already in self._config)
        self._config = DEFAULT_CONFIG.copy()

        # 2. Load from configuration file if specified and exists
        if self.config_path:
            if os.path.exists(self.config_path):
                try:
                    with open(self.config_path) as f:
                        file_config = yaml.safe_load(f)
                        if file_config and isinstance(file_config, dict):
                            self._config.update(file_config)
                except Exception as e:
                    raise ConfigurationError(
                        f"Failed to parse config file: {self.config_path}",
                        details={"original_error": str(e)},
                    )
            else:
                # If path was explicitly provided but does not exist, raise an error
                raise ConfigurationError(
                    f"Config file not found at {self.config_path}"
                )
        else:
            # Look for default dataforge.yaml in current working directory
            default_path = "dataforge.yaml"
            if os.path.exists(default_path):
                try:
                    with open(default_path) as f:
                        file_config = yaml.safe_load(f)
                        if file_config and isinstance(file_config, dict):
                            self._config.update(file_config)
                except Exception as e:
                    raise ConfigurationError(
                        "Failed to parse default config file dataforge.yaml",
                        details={"original_error": str(e)},
                    )

        # 3. Override with environment variables
        for key in self._config.keys():
            env_key = f"DATAFORGE_{key.upper()}"
            if env_key in os.environ:
                self._config[key] = os.environ[env_key]

        # 4. Validate configuration
        self.validate()

    def validate(self) -> None:
        """Validates configuration values."""
        log_level = self._config.get("log_level", "").upper()
        if log_level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ConfigurationError(
                f"Invalid log level: {log_level}. Must be one of DEBUG, INFO, WARNING, ERROR, CRITICAL"
            )

        log_format = self._config.get("log_format", "").upper()
        if log_format not in {"TEXT", "JSON"}:
            raise ConfigurationError(
                f"Invalid log format: {log_format}. Must be either TEXT or JSON"
            )

    @property
    def log_level(self) -> str:
        return str(self._config["log_level"]).upper()

    @property
    def log_format(self) -> str:
        return str(self._config["log_format"]).upper()

    @property
    def database_url(self) -> str:
        return str(self._config["database_url"])

    @property
    def redis_url(self) -> str:
        return str(self._config["redis_url"])

    @property
    def ai_provider(self) -> str:
        return str(self._config["ai_provider"])

    @property
    def ai_api_key(self) -> str:
        return str(self._config["ai_api_key"])

    def get(self, key: str, default: Any = None) -> Any:
        """Helper to get a dynamic configuration option."""
        return self._config.get(key, default)


# Global configuration instance
settings = ConfigManager()
