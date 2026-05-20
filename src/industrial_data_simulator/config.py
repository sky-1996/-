from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field


class ScenarioConfig(BaseModel):
    name: str
    display_name: str
    abnormal_ratio: float = Field(default=0.1, ge=0.0, le=0.8)
    sensors: list[str] = Field(default_factory=list)
    defect_types: list[str] = Field(default_factory=list)


class SimulatorConfig(BaseModel):
    project_name: str = "industrial_multi_type_demo"
    random_seed: int = 42
    sample_size: int = Field(default=240, ge=24)
    image_count: int = Field(default=12, ge=0)
    output_formats: list[Literal["csv", "jsonl"]] = Field(default_factory=lambda: ["csv", "jsonl"])
    scenarios: list[ScenarioConfig]


def load_config(path: Path) -> SimulatorConfig:
    with path.open("r", encoding="utf-8") as file:
        payload = yaml.safe_load(file)
    return SimulatorConfig.model_validate(payload)

