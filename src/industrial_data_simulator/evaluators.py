from __future__ import annotations

from pathlib import Path

import pandas as pd

from industrial_data_simulator.config import SimulatorConfig


class QualityEvaluator:
    """Lightweight quality report for prototype synthetic data packages."""

    def evaluate(
        self,
        config: SimulatorConfig,
        time_series: pd.DataFrame,
        structured: pd.DataFrame,
        event_logs: list[dict],
        image_paths: list[Path],
    ) -> dict:
        scenario_reports = []
        for scenario in config.scenarios:
            ts_part = time_series[time_series["scenario"] == scenario.name]
            st_part = structured[structured["scenario"] == scenario.name]
            log_part = [item for item in event_logs if item["scenario"] == scenario.name]

            abnormal_ratio = float(ts_part["is_abnormal"].mean()) if not ts_part.empty else 0.0
            value_columns = [col for col in scenario.sensors if col in ts_part.columns]
            scoped_columns = ["timestamp", "scenario", "state", "is_abnormal", *value_columns]
            missing_rate = float(ts_part[scoped_columns].isna().mean().mean()) if not ts_part.empty else 1.0
            diversity_score = self._diversity_score(ts_part, value_columns)
            rule_score = self._rule_score(ts_part, value_columns)
            target_gap = abs(abnormal_ratio - scenario.abnormal_ratio)
            scenario_score = max(0.0, 1.0 - target_gap) * 0.35 + diversity_score * 0.3 + rule_score * 0.25 + (1.0 - missing_rate) * 0.1

            scenario_reports.append(
                {
                    "scenario": scenario.name,
                    "display_name": scenario.display_name,
                    "rows": int(len(ts_part)),
                    "structured_rows": int(len(st_part)),
                    "event_logs": int(len(log_part)),
                    "target_abnormal_ratio": round(scenario.abnormal_ratio, 4),
                    "actual_abnormal_ratio": round(abnormal_ratio, 4),
                    "missing_rate": round(missing_rate, 4),
                    "diversity_score": round(diversity_score, 4),
                    "rule_consistency_score": round(rule_score, 4),
                    "prototype_match_score": round(scenario_score * 100, 2),
                }
            )

        average_score = sum(item["prototype_match_score"] for item in scenario_reports) / max(len(scenario_reports), 1)
        return {
            "project_name": config.project_name,
            "note": "当前为原型评估分，不代表真实数据匹配度验收结果；接入真实样本后可替换为真实/生成数据相似度评估。",
            "overall_prototype_score": round(average_score, 2),
            "time_series_rows": int(len(time_series)),
            "structured_rows": int(len(structured)),
            "event_log_count": int(len(event_logs)),
            "image_count": int(len(image_paths)),
            "scenario_reports": scenario_reports,
        }

    def _diversity_score(self, frame: pd.DataFrame, columns: list[str]) -> float:
        if frame.empty or not columns:
            return 0.0
        normalized_std = []
        for column in columns:
            series = frame[column].dropna()
            if series.empty:
                continue
            mean_value = abs(float(series.mean()))
            std_value = float(series.std())
            normalized_std.append(min(std_value / (mean_value + 1e-6), 1.0))
        if not normalized_std:
            return 0.0
        return float(sum(normalized_std) / len(normalized_std))

    def _rule_score(self, frame: pd.DataFrame, columns: list[str]) -> float:
        if frame.empty or not columns:
            return 0.0
        valid = 0
        total = 0
        for column in columns:
            series = frame[column].dropna()
            total += len(series)
            valid += int(((series >= 0) & (series < 100000)).sum())
        return valid / max(total, 1)
