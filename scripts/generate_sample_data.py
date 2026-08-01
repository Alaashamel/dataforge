#!/usr/bin/env python3
"""Generate a sample dataset for local development and testing."""

import argparse
import sys


def generate_csv(path: str, rows: int = 1000) -> None:
    """Generate a sample CSV with intentional data quality issues."""
    # Implementation placeholder
    pass


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate sample datasets for DataForge development"
    )
    parser.add_argument("--format", choices=["csv", "parquet"], default="csv")
    parser.add_argument("--rows", type=int, default=1000)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    if args.format == "csv":
        generate_csv(args.output, args.rows)

    return 0


if __name__ == "__main__":
    sys.exit(main())
