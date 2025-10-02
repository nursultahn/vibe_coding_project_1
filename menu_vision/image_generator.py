"""Image generation via the ChatGPT Images API."""

from __future__ import annotations

import base64
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

from openai import OpenAI
from slugify import slugify


@dataclass(slots=True)
class GenerationConfig:
    """Configuration for ChatGPT image generation."""

    output_dir: Path | str
    model: str = "gpt-image-1"
    size: str = "1024x1024"
    quality: str = "standard"

    def ensure_output_dir(self) -> None:
        """Ensure the target directory exists."""

        if not isinstance(self.output_dir, Path):
            self.output_dir = Path(self.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)


class ChatGPTImageGenerator:
    """Generate menu illustrations using the ChatGPT Images API.

    The generator relies on the :mod:`openai` Python SDK and expects the
    ``OPENAI_API_KEY`` environment variable to be configured. Each prompt is sent
    to the ``images.generate`` endpoint and the resulting base64 encoded payload
    is decoded to a PNG image on disk.
    """

    def __init__(self, config: GenerationConfig, client: OpenAI | None = None) -> None:
        self.config = config
        self.client = client or OpenAI()
        self.config.ensure_output_dir()

    def generate(self, prompts: Sequence[str] | Iterable[str]) -> list[Path]:
        """Generate illustrative images for the provided prompts."""

        generated_paths: list[Path] = []
        for prompt in prompts:
            path = self._generate_single(prompt)
            generated_paths.append(path)
        return generated_paths

    def _generate_single(self, prompt: str) -> Path:
        """Generate a single image for ``prompt``."""

        response = self.client.images.generate(
            model=self.config.model,
            prompt=prompt,
            size=self.config.size,
            quality=self.config.quality,
            response_format="b64_json",
        )
        image_base64 = response.data[0].b64_json
        image_bytes = base64.b64decode(image_base64)

        filename = f"{slugify(prompt) or 'menu-item'}.png"
        path = self.config.output_dir / filename
        path.write_bytes(image_bytes)
        return path
