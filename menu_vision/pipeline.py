"""End-to-end pipeline for generating illustrative menu images."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

from .image_generator import GenerationConfig, ImageGenerator
from .menu_parser import MenuItem, MenuParser
from .ocr import MenuOCR


@dataclass
class PipelineResult:
    """Container for pipeline output."""

    items: List[MenuItem]
    image_paths: List[Path]


class MenuIllustrationPipeline:
    """Full pipeline for converting menu photos into illustrated menu items."""

    def __init__(
        self,
        ocr: MenuOCR | None = None,
        parser: MenuParser | None = None,
        image_generator: ImageGenerator | None = None,
    ) -> None:
        self.ocr = ocr or MenuOCR()
        self.parser = parser or MenuParser()
        if image_generator is not None:
            self.image_generator = image_generator
        else:
            raise ValueError("image_generator must be provided")

    def run(self, image_path: Path | str) -> PipelineResult:
        """Execute the OCR, parsing, and image generation pipeline."""

        lines = list(self.ocr.extract_lines(image_path))
        items = self.parser.parse(lines)
        prompts = [item.prompt() for item in items]
        image_paths = self.image_generator.generate(prompts)
        return PipelineResult(items=items, image_paths=image_paths)

    @classmethod
    def from_output_dir(cls, output_dir: Path | str) -> "MenuIllustrationPipeline":
        """Construct a pipeline using the default components."""

        output_path = Path(output_dir)
        generator = ImageGenerator(GenerationConfig(output_dir=output_path))
        return cls(image_generator=generator)
