from __future__ import annotations

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from industrial_data_simulator.config import SimulatorConfig


class TextLogGenerator:
    def __init__(self, rng: np.random.Generator) -> None:
        self.rng = rng

    def generate(self, config: SimulatorConfig, time_series: pd.DataFrame) -> list[dict]:
        logs: list[dict] = []
        base_time = datetime(2026, 1, 1, 8, 0, 0)

        for scenario in config.scenarios:
            scenario_frame = time_series[time_series["scenario"] == scenario.name]
            abnormal_rows = scenario_frame[scenario_frame["is_abnormal"] == 1]
            normal_rows = scenario_frame[scenario_frame["is_abnormal"] == 0]
            sampled_abnormal = abnormal_rows.sample(
                n=min(10, len(abnormal_rows)),
                random_state=int(self.rng.integers(0, 100000)),
            )
            sampled_normal = normal_rows.sample(
                n=min(6, len(normal_rows)),
                random_state=int(self.rng.integers(0, 100000)),
            )

            for index, (_, row) in enumerate(sampled_abnormal.iterrows()):
                logs.append(
                    {
                        "event_id": f"{scenario.name}-alarm-{index + 1:03d}",
                        "timestamp": (base_time + timedelta(minutes=15 * len(logs))).isoformat(),
                        "scenario": scenario.name,
                        "level": self.rng.choice(["warning", "major", "critical"], p=[0.55, 0.35, 0.10]).item(),
                        "event_type": "abnormal_alarm",
                        "message": self._abnormal_message(scenario.display_name, scenario.sensors, row),
                    }
                )

            for index, (_, row) in enumerate(sampled_normal.iterrows()):
                logs.append(
                    {
                        "event_id": f"{scenario.name}-normal-{index + 1:03d}",
                        "timestamp": (base_time + timedelta(minutes=15 * len(logs))).isoformat(),
                        "scenario": scenario.name,
                        "level": "info",
                        "event_type": "routine_inspection",
                        "message": self._normal_message(scenario.display_name, scenario.sensors, row),
                    }
                )

        return logs

    def _abnormal_message(self, display_name: str, sensors: list[str], row: pd.Series) -> str:
        sensor = self.rng.choice(sensors).item() if sensors else "sensor"
        value = row.get(sensor, "N/A")
        templates = [
            "{scene}监测到{sensor}波动异常，当前值为{value}，建议关注设备负载与运行状态。",
            "{scene}出现疑似异常工况，{sensor}指标偏离正常区间，当前采样值为{value}。",
            "{scene}触发异常告警，关联参数{sensor}变化明显，需结合巡检记录进一步确认。",
        ]
        return self.rng.choice(templates).item().format(scene=display_name, sensor=sensor, value=value)

    def _normal_message(self, display_name: str, sensors: list[str], row: pd.Series) -> str:
        sensor = self.rng.choice(sensors).item() if sensors else "sensor"
        value = row.get(sensor, "N/A")
        templates = [
            "{scene}例行巡检完成，{sensor}当前值为{value}，设备状态保持稳定。",
            "{scene}运行状态正常，{sensor}指标未见明显异常。",
            "{scene}完成周期性采样，关键参数{sensor}处于可接受范围。",
        ]
        return self.rng.choice(templates).item().format(scene=display_name, sensor=sensor, value=value)

