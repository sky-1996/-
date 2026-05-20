from __future__ import annotations

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from industrial_data_simulator.config import SimulatorConfig


class TimeSeriesGenerator:
    def __init__(self, rng: np.random.Generator) -> None:
        self.rng = rng

    def generate(self, config: SimulatorConfig) -> pd.DataFrame:
        frames = []
        rows_per_scenario = max(24, config.sample_size // max(len(config.scenarios), 1))
        start = datetime(2026, 1, 1, 0, 0, 0)

        for scenario in config.scenarios:
            timestamps = [start + timedelta(minutes=10 * index) for index in range(rows_per_scenario)]
            abnormal_flags = self.rng.random(rows_per_scenario) < scenario.abnormal_ratio
            payload: dict[str, object] = {
                "timestamp": timestamps,
                "scenario": scenario.name,
                "state": ["abnormal" if flag else "normal" for flag in abnormal_flags],
                "is_abnormal": abnormal_flags.astype(int),
            }

            for sensor in scenario.sensors:
                payload[sensor] = self._sensor_values(sensor, rows_per_scenario, abnormal_flags)

            frames.append(pd.DataFrame(payload))

        return pd.concat(frames, ignore_index=True)

    def _sensor_values(self, sensor: str, size: int, abnormal_flags: np.ndarray) -> np.ndarray:
        baseline, amplitude, noise = self._profile(sensor)
        steps = np.arange(size)
        seasonal = np.sin(steps / 8.0) * amplitude
        random_noise = self.rng.normal(0, noise, size)
        values = baseline + seasonal + random_noise

        if abnormal_flags.any():
            drift = self.rng.normal(amplitude * 2.0, noise * 1.5, size)
            spike = self.rng.exponential(amplitude, size)
            values = np.where(abnormal_flags, values + drift + spike, values)

        return np.round(np.clip(values, 0, None), 4)

    def _profile(self, sensor: str) -> tuple[float, float, float]:
        profiles = {
            "temperature": (58.0, 5.0, 1.8),
            "vibration": (2.6, 0.7, 0.25),
            "current": (32.0, 4.0, 1.4),
            "spindle_speed": (1500.0, 120.0, 35.0),
            "voltage": (220.0, 8.0, 2.0),
            "load": (72.0, 10.0, 3.0),
            "transformer_temperature": (66.0, 6.0, 2.2),
            "throughput": (180.0, 18.0, 6.0),
            "queue_length": (16.0, 5.0, 2.0),
            "energy_consumption": (560.0, 45.0, 16.0),
            "downtime_minutes": (4.0, 2.0, 1.0),
        }
        return profiles.get(sensor, (50.0, 5.0, 1.5))

