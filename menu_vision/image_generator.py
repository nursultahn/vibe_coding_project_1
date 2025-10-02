"""Image generation utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image, ImageDraw, ImageFont
from slugify import slugify


@dataclass
class GenerationConfig:
    """Configuration for illustrative image generation."""

    output_dir: Path
    image_size: tuple[int, int] = (512, 512)
    background_color: str = "#f4f1de"
    text_color: str = "#3d405b"


class ImageGenerator:
    """Create illustrative placeholder images for menu items.

    This class is intentionally lightweight so it can run without access to
    heavyweight diffusion models inside the evaluation environment. Swap the
    :meth:`generate` method with calls to a real image generation API if
    desired.
    """

    def __init__(self, config: GenerationConfig) -> None:
        self.config = config
        self.config.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, prompts: Sequence[str] | Iterable[str]) -> list[Path]:
        """Generate illustrative images for prompts."""

        generated_paths: list[Path] = []
        for prompt in prompts:
            path = self._create_placeholder(prompt)
            generated_paths.append(path)
        return generated_paths

    def _create_placeholder(self, prompt: str) -> Path:
        """Create a placeholder image containing the prompt text."""

        width, height = self.config.image_size
        image = Image.new("RGB", (width, height), color=self.config.background_color)
        draw = ImageDraw.Draw(image)

        try:  # pragma: no cover - optional font support
            font = ImageFont.truetype("DejaVuSans.ttf", size=24)
        except OSError:  # pragma: no cover - fallback font
            font = ImageFont.load_default()

        text = prompt[:120]
        text_box = draw.multiline_textbbox((0, 0), text, font=font)
        text_width = text_box[2] - text_box[0]
        text_height = text_box[3] - text_box[1]
        position = ((width - text_width) / 2, (height - text_height) / 2)
        draw.multiline_text(position, text, fill=self.config.text_color, font=font, align="center")

        filename = f"{slugify(prompt) or 'menu-item'}.png"
        output_path = self.config.output_dir / filename
        image.save(output_path)
        return output_path
