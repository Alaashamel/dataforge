# Configuration

DataForge configuration follows a strict hierarchical precedence model.

## Precedence (highest to lowest)

1. **CLI Flags** — command-line arguments override everything
2. **Environment Variables** — `DATAFORGE_*` variables
3. **Config File** — `dataforge.yaml` in the current working directory
4. **Defaults** — built-in framework defaults

## Configuration File

DataForge looks for `dataforge.yaml` in the current working directory.

```yaml
log_level: INFO
log_format: JSON
database_url: postgresql://postgres:password@localhost:5432/dataforge
redis_url: redis://localhost:6379/0
ai_provider: openai
ai_api_key: ""
```

## Environment Variables

All configuration keys can be set via environment variables using the prefix `DATAFORGE_`.

```bash
export DATAFORGE_LOG_LEVEL=DEBUG
export DATAFORGE_DATABASE_URL=postgresql://user:pass@host:5432/db
```

## CLI Flags

CLI flags take highest precedence. See `dataforge --help` for available flags.

## Validation

Invalid configuration values raise `ConfigurationError` with descriptive messages explaining the valid options.
