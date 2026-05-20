from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from industrial_data_simulator.config import SimulatorConfig
from industrial_data_simulator.models import GeneratedDataPackage


class DataPackageExporter:
    def export(self, config: SimulatorConfig, package: GeneratedDataPackage, output_dir: Path) -> None:
        output_dir.mkdir(parents=True, exist_ok=True)

        package.time_series.to_csv(output_dir / "time_series.csv", index=False, encoding="utf-8-sig")
        package.structured.to_csv(output_dir / "structured.csv", index=False, encoding="utf-8-sig")

        with (output_dir / "event_logs.jsonl").open("w", encoding="utf-8") as file:
            for item in package.event_logs:
                file.write(json.dumps(item, ensure_ascii=False) + "\n")

        with (output_dir / "quality_report.json").open("w", encoding="utf-8") as file:
            json.dump(package.quality_report, file, ensure_ascii=False, indent=2)

        manifest = {
            "project_name": config.project_name,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "scenario_count": len(config.scenarios),
            "sample_size": config.sample_size,
            "image_count": len(package.image_paths),
            "artifacts": {
                "time_series": "time_series.csv",
                "structured": "structured.csv",
                "event_logs": "event_logs.jsonl",
                "quality_report": "quality_report.json",
                "images": "images/",
            },
        }
        with (output_dir / "manifest.json").open("w", encoding="utf-8") as file:
            json.dump(manifest, file, ensure_ascii=False, indent=2)

