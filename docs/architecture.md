# Architecture

DataForge features a modular, clean hexagonal architecture.

## Monorepo Layout

```
dataforge/
├── packages/
│   ├── dataforge-core/       # Base models and interfaces
│   ├── dataforge-profiler/   # Profiling adapters and statistics
│   ├── dataforge-validation/ # Rules engine and DSL
│   └── ...
```

The `dataforge-core` package defines the contract interfaces and basic models, ensuring it remains lightweight and framework-agnostic.
