from __future__ import annotations

from pathlib import Path

import numpy as np

from industrial_data_simulator.config import SimulatorConfig
from industrial_data_simulator.evaluators import QualityEvaluator
from industrial_data_simulator.exporters import DataPackageExporter
from industrial_data_simulator.generators.image import ImageGenerator
from industrial_data_simulator.generators.structured import StructuredGenerator
from industrial_data_simulator.generators.text import TextLogGenerator
from industrial_data_simulator.generators.time_series import TimeSeriesGenerator
from industrial_data_simulator.models import GeneratedDataPackage


class SimulatorEngine:
    def __init__(self, config: SimulatorConfig) -> None:
        self.config = config
        self.rng = np.random.default_rng(config.random_seed)

    def generate(self, output_dir: Path) -> GeneratedDataPackage:
        output_dir.mkdir(parents=True, exist_ok=True)
        image_dir = output_dir / "images"

        time_series = TimeSeriesGenerator(self.rng).generate(self.config)
        structured = StructuredGenerator(self.rng).generate(self.config)
        event_logs = TextLogGenerator(self.rng).generate(self.config, time_series)
        image_paths = ImageGenerator(self.rng).generate(self.config, image_dir)
        quality_report = QualityEvaluator().evaluate(self.config, time_series, structured, event_logs, image_paths)

        package = GeneratedDataPackage(
            time_series=time_series,
            structured=structured,
            event_logs=event_logs,
            image_paths=image_paths,
            quality_report=quality_report,
        )
        DataPackageExporter().export(self.config, package, output_dir)
        return package

