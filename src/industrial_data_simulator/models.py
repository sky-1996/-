from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class GeneratedDataPackage:
    """Container for all generated data artifacts before export."""

    time_series: pd.DataFrame
    structured: pd.DataFrame
    event_logs: list[dict]
    image_paths: list[Path]
    quality_report: dict

