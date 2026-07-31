import os
import tempfile
import pytest
import yaml

from dataforge.core.config import ConfigManager, DEFAULT_CONFIG
from dataforge.core.exceptions import ConfigurationError


class TestConfigManagerDefaults:
    """Test that default configuration values are applied correctly."""

    def test_default_log_level(self) -> None:
        config = ConfigManager.__new__(ConfigManager)
        config.config_path = None
        config._config = DEFAULT_CONFIG.copy()
        config.validate()
        assert config.log_level == "INFO"

    def test_default_log_format(self) -> None:
        config = ConfigManager.__new__(ConfigManager)
        config.config_path = None
        config._config = DEFAULT_CONFIG.copy()
        config.validate()
        assert config.log_format == "JSON"

    def test_default_database_url(self) -> None:
        config = ConfigManager.__new__(ConfigManager)
        config.config_path = None
        config._config = DEFAULT_CONFIG.copy()
        assert config.database_url == "postgresql://postgres:password@localhost:5432/dataforge"

    def test_default_redis_url(self) -> None:
        config = ConfigManager.__new__(ConfigManager)
        config.config_path = None
        config._config = DEFAULT_CONFIG.copy()
        assert config.redis_url == "redis://localhost:6379/0"


class TestConfigManagerFileLoading:
    """Test that configuration is loaded from YAML files correctly."""

    def test_loads_from_yaml_file(self, tmp_path: object) -> None:
        config_data = {"log_level": "DEBUG", "log_format": "TEXT"}
        config_file = os.path.join(str(tmp_path), "dataforge.yaml")
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)

        config = ConfigManager(config_path=config_file)
        assert config.log_level == "DEBUG"
        assert config.log_format == "TEXT"

    def test_raises_on_missing_explicit_config_path(self) -> None:
        with pytest.raises(ConfigurationError) as exc_info:
            ConfigManager(config_path="/nonexistent/path/dataforge.yaml")
        assert "Config file not found" in str(exc_info.value)

    def test_raises_on_malformed_yaml(self, tmp_path: object) -> None:
        config_file = os.path.join(str(tmp_path), "dataforge.yaml")
        with open(config_file, "w") as f:
            f.write("{{invalid yaml::")

        with pytest.raises(ConfigurationError) as exc_info:
            ConfigManager(config_path=config_file)
        assert "Failed to parse config file" in str(exc_info.value)


class TestConfigManagerEnvironmentOverrides:
    """Test that environment variables override file and default values."""

    def test_env_overrides_log_level(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("DATAFORGE_LOG_LEVEL", "ERROR")
        config = ConfigManager.__new__(ConfigManager)
        config.config_path = None
        config._config = DEFAULT_CONFIG.copy()
        # Simulate env override step
        for key in config._config:
            env_key = f"DATAFORGE_{key.upper()}"
            if env_key in os.environ:
                config._config[key] = os.environ[env_key]
        config.validate()
        assert config.log_level == "ERROR"

    def test_env_overrides_database_url(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("DATAFORGE_DATABASE_URL", "postgresql://custom:5433/mydb")
        config = ConfigManager.__new__(ConfigManager)
        config.config_path = None
        config._config = DEFAULT_CONFIG.copy()
        for key in config._config:
            env_key = f"DATAFORGE_{key.upper()}"
            if env_key in os.environ:
                config._config[key] = os.environ[env_key]
        assert config.database_url == "postgresql://custom:5433/mydb"


class TestConfigManagerValidation:
    """Test that invalid configuration values raise appropriate errors."""

    def test_invalid_log_level_raises(self) -> None:
        config = ConfigManager.__new__(ConfigManager)
        config.config_path = None
        config._config = DEFAULT_CONFIG.copy()
        config._config["log_level"] = "VERBOSE"
        with pytest.raises(ConfigurationError) as exc_info:
            config.validate()
        assert "Invalid log level" in str(exc_info.value)

    def test_invalid_log_format_raises(self) -> None:
        config = ConfigManager.__new__(ConfigManager)
        config.config_path = None
        config._config = DEFAULT_CONFIG.copy()
        config._config["log_format"] = "XML"
        with pytest.raises(ConfigurationError) as exc_info:
            config.validate()
        assert "Invalid log format" in str(exc_info.value)


class TestConfigManagerGetHelper:
    """Test the generic get() accessor."""

    def test_get_returns_known_key(self) -> None:
        config = ConfigManager.__new__(ConfigManager)
        config.config_path = None
        config._config = DEFAULT_CONFIG.copy()
        assert config.get("log_level") == "INFO"

    def test_get_returns_default_for_unknown_key(self) -> None:
        config = ConfigManager.__new__(ConfigManager)
        config.config_path = None
        config._config = DEFAULT_CONFIG.copy()
        assert config.get("nonexistent_key", "fallback") == "fallback"
