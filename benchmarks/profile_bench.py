"""Benchmark: Profiling performance across adapters."""

import statistics
import time


def benchmark_adapter(adapter_name, loader_fn, iterations=5):
    """Benchmark a profiling adapter."""
    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        dataset = loader_fn()
        _profile = dataset.profile()
        elapsed = time.perf_counter() - start
        times.append(elapsed)

    return {
        "adapter": adapter_name,
        "mean": statistics.mean(times),
        "median": statistics.median(times),
        "stdev": statistics.stdev(times) if len(times) > 1 else 0.0,
        "iterations": iterations,
    }

if __name__ == "__main__":
    print("DataForge Profiling Benchmarks")
    print("Run with: uv run python benchmarks/profile_bench.py")
