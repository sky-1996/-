from __future__ import annotations

import numpy as np
import pandas as pd

from industrial_data_simulator.config import SimulatorConfig


class StructuredGenerator:
    def __init__(self, rng: np.random.Generator) -> None:
        self.rng = rng

    def generate(self, config: SimulatorConfig) -> pd.DataFrame:
        rows = []
        rows_per_scenario = max(12, config.sample_size // max(len(config.scenarios), 1) // 2)

        for scenario in config.scenarios:
            for index in range(rows_per_scenario):
                is_abnormal = bool(self.rng.random() < scenario.abnormal_ratio)
                planned_quantity = int(self.rng.integers(80, 240))
                completion_rate = float(self.rng.normal(0.96 if not is_abnormal else 0.78, 0.06))
                energy_score = float(self.rng.normal(82 if not is_abnormal else 68, 6))
                quality_score = float(self.rng.normal(95 if not is_abnormal else 81, 5))

                rows.append(
                    {
                        "record_id": f"{scenario.name}-{index + 1:04d}",
                        "scenario": scenario.name,
                        "state": "abnormal" if is_abnormal else "normal",
                        "planned_quantity": planned_quantity,
                        "actual_quantity": max(0, int(planned_quantity * completion_rate)),
                        "completion_rate": round(max(0.0, min(completion_rate, 1.2)), 4),
                        "energy_efficiency_score": round(max(0.0, min(energy_score, 100.0)), 2),
                        "quality_score": round(max(0.0, min(quality_score, 100.0)), 2),
                        "shift": self.rng.choice(["day", "middle", "night"]).item(),
                    }
                )

        return pd.DataFrame(rows)

