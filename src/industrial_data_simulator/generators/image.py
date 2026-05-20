from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from industrial_data_simulator.config import SimulatorConfig


class ImageGenerator:
    def __init__(self, rng: np.random.Generator) -> None:
        self.rng = rng

    def generate(self, config: SimulatorConfig, output_dir: Path) -> list[Path]:
        output_dir.mkdir(parents=True, exist_ok=True)
        paths: list[Path] = []
        image_per_scenario = max(1, config.image_count // max(len(config.scenarios), 1)) if config.image_count else 0

        for scenario in config.scenarios:
            for index in range(image_per_scenario):
                defect_type = self.rng.choice(scenario.defect_types).item() if scenario.defect_types else "generic"
                image = self._base_texture()
                self._draw_defect(image, defect_type)
                image = image.filter(ImageFilter.GaussianBlur(radius=0.25))
                path = output_dir / f"{scenario.name}_{defect_type}_{index + 1:03d}.png"
                image.save(path)
                paths.append(path)

        return paths

    def _base_texture(self) -> Image.Image:
        width, height = 160, 120
        base = self.rng.normal(156, 16, (height, width)).clip(70, 220).astype(np.uint8)
        rgb = np.stack([base, base, base], axis=-1)
        return Image.fromarray(rgb, mode="RGB")

    def _draw_defect(self, image: Image.Image, defect_type: str) -> None:
        draw = ImageDraw.Draw(image)
        width, height = image.size
        color = tuple(int(value) for value in self.rng.integers(20, 90, size=3))

        if defect_type in {"scratch", "crack"}:
            points = []
            x = int(self.rng.integers(10, width - 10))
            y = int(self.rng.integers(10, height - 10))
            for _ in range(5):
                x = max(5, min(width - 5, x + int(self.rng.integers(-25, 26))))
                y = max(5, min(height - 5, y + int(self.rng.integers(-18, 19))))
                points.append((x, y))
            draw.line(points, fill=color, width=int(self.rng.integers(2, 5)))
        elif defect_type in {"stain", "hotspot", "corrosion", "oil_leak"}:
            x0 = int(self.rng.integers(10, width - 50))
            y0 = int(self.rng.integers(10, height - 40))
            x1 = x0 + int(self.rng.integers(25, 55))
            y1 = y0 + int(self.rng.integers(18, 45))
            fill = color if defect_type != "hotspot" else (220, 90, 35)
            draw.ellipse((x0, y0, x1, y1), fill=fill)
        else:
            x0 = int(self.rng.integers(20, width - 45))
            y0 = int(self.rng.integers(20, height - 45))
            x1 = x0 + int(self.rng.integers(18, 42))
            y1 = y0 + int(self.rng.integers(18, 42))
            draw.rectangle((x0, y0, x1, y1), outline=color, width=3)

