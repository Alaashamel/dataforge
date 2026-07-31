# Contributing to DataForge

Thank you for your interest in contributing to DataForge! As an open-source project, we welcome contributions of all kinds, including bug fixes, new features, documentation, and tutorials.

## Development Setup

We use `uv` for python workspace management.

1. Clone the repository:
   ```bash
   git clone https://github.com/username/dataforge.git
   cd dataforge
   ```

2. Sync the dependencies and virtual environment:
   ```bash
   uv sync
   ```

3. Enable pre-commit hooks:
   ```bash
   uv run pre-commit install
   ```

## Code Quality

All code must pass formatting, linting, and type checking:

```bash
# Run linter
uv run ruff check .

# Run formatter check
uv run ruff format --check .

# Run type checker
uv run mypy packages/
```

## Pull Request Guidelines

* Create a feature branch with a descriptive name (e.g. `feature/add-duckdb-adapter`).
* Ensure all tests pass.
* Use Conventional Commit messages:
  - `feat(module): description`
  - `fix(module): description`
  - `docs(module): description`
  - `refactor(module): description`
  - `test(module): description`
  - `ci: description`
