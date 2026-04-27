from __future__ import annotations

import argparse
import json

from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the EMS assessment ETL pipeline.")
    parser.add_argument(
        "--config",
        help="Optional path to a JSON settings file. Relative paths are resolved from the project root.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    metrics = run_pipeline(args.config)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
