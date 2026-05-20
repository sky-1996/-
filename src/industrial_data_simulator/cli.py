from __future__ import annotations

import argparse
from pathlib import Path

from rich.console import Console
from rich.table import Table

from industrial_data_simulator.config import load_config
from industrial_data_simulator.engine import SimulatorEngine


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Industrial multi-type data simulator")
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate = subparsers.add_parser("generate", help="Generate a synthetic industrial data package")
    generate.add_argument("--config", type=Path, required=True, help="Path to YAML config file")
    generate.add_argument("--output", type=Path, required=True, help="Output directory")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "generate":
        config = load_config(args.config)
        package = SimulatorEngine(config).generate(args.output)
        _print_summary(args.output, package.quality_report)


def _print_summary(output_dir: Path, quality_report: dict) -> None:
    console = Console()
    console.print(f"[bold green]Generated data package:[/bold green] {output_dir}")
    console.print(f"Overall prototype score: {quality_report['overall_prototype_score']}")

    table = Table(title="Scenario Summary")
    table.add_column("Scenario")
    table.add_column("Rows", justify="right")
    table.add_column("Abnormal Ratio", justify="right")
    table.add_column("Score", justify="right")

    for item in quality_report["scenario_reports"]:
        table.add_row(
            item["display_name"],
            str(item["rows"]),
            str(item["actual_abnormal_ratio"]),
            str(item["prototype_match_score"]),
        )
    console.print(table)


if __name__ == "__main__":
    main()

