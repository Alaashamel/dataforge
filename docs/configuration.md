# Configuration

DataForge uses a hierarchical configuration system.

## Precedence Order (highest to lowest)

1. **CLI flags** — Command-line arguments override everything.
2. **Environment variables** — Variables prefixed with `DATAFORGE_` (e.g. `DATAFORGE_LOG_LEVEL=DEBUG`).
3. **Config file** — A `dataforge.yaml` file in the working directory or specified via `DATAFORGE_CONFIG_PATH`.
4. **Defaults** — Built-in default values.

## Default Values

| Key            | Default                                                       |
| -------------- | ------------------------------------------------------------- |
| `log_level`    | `INFO`                                                        |
| `log_format`   | `JSON`                                                        |
| `database_url` | `postgresql://postgres:password@localhost:5432/dataforge`      |
| `redis_url`    | `redis://localhost:6379/0`                                    |
| `ai_provider`  | `openai`                                                      |
| `ai_api_key`   | (empty)                                                       |

## Example `dataforge.yaml`

```yaml
log_level: DEBUG
log_format: TEXT
database_url: postgresql://user:pass@db.example.com:5432/mydb
```

## Environment Variables

Every key in the config table maps to an environment variable with the `DATAFORGE_` prefix:

```bash
export DATAFORGE_LOG_LEVEL=WARNING
export DATAFORGE_DATABASE_URL=postgresql://prod:secret@prodhost/dataforge
```
