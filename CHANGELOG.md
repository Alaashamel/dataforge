# Changelog

All notable changes to DataForge will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial project foundation and monorepo structure
- Core domain models: `DataSource`, `Schema`, `FieldSchema`, `Severity`
- Configuration manager with environment variable overrides
- Structured JSON logging with tracing metadata
- Exception hierarchy with error codes
- Hatchling build configuration for all packages
- Ruff linting, formatting, and mypy strict type checking
- Pre-commit hooks
- GitHub Actions CI workflow
- Docker development environment (PostgreSQL, Redis)
- MkDocs documentation skeleton

## [0.1.0-alpha.1] - 2026-08-01

### Added
- First public alpha release of DataForge Core
- `dataforge-core` package with foundational abstractions
- `dataforge-profiler`, `dataforge-validation`, `dataforge-drift`, `dataforge-ml`, `dataforge-reports`, `dataforge-cli`, `dataforge-api`, `dataforge-plugins` package skeletons
- Apache 2.0 License
- Contributing guide, Code of Conduct, Security Policy

[Unreleased]: https://github.com/username/dataforge/compare/v0.1.0-alpha.1...HEAD
[0.1.0-alpha.1]: https://github.com/username/dataforge/releases/tag/v0.1.0-alpha.1
