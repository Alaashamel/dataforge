"""Benchmark: Validation engine performance."""

import statistics
import time


def benchmark_validation(validator_name, run_fn, iterations=5):
    """Benchmark a validation engine."""
    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        _result = run_fn()
        elapsed = time.perf_counter() - start
        times.append(elapsed)

    return {
        "validator": validator_name,
        "mean": statistics.mean(times),
        "median": statistics.median(times),
        "stdev": statistics.stdev(times) if len(times) > 1 else 0.0,
        "iterations": iterations,
    }

if __name__ == "__main__":
    print("DataForge Validation Benchmarks")
    print("Run with: uv run python benchmarks/validation_bench.py")
