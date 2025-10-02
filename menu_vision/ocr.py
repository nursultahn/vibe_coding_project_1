"""Optical character recognition helpers for menu photos."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence

from PIL import Image

try:  # pragma: no cover - import guard
    import pytesseract
except (ImportError, ModuleNotFoundError):  # pragma: no cover - optional dependency
    pytesseract = None


@dataclass
class OCRResult:
    """Container for OCR results."""

    raw_text: str
    lines: Sequence[str]

    def as_lines(self) -> List[str]:
        """Return the text as a list of non-empty lines."""

        return [line.strip() for line in self.lines if line.strip()]


class MenuOCR:
    """Wrapper around :mod:`pytesseract` for extracting text from menu images."""

    def __init__(self, language: str = "eng") -> None:
        self.language = language

    def extract_text(self, image_path: Path | str) -> OCRResult:
        """Run OCR on a menu image.

        Parameters
        ----------
        image_path:
            Path to the menu photograph.
        """

        if pytesseract is None:
            raise RuntimeError(
                "pytesseract is not installed. Install the optional dependency "
                "or configure MenuOCR to use a different backend."
            )

        image = Image.open(image_path)
        raw_text = pytesseract.image_to_string(image, lang=self.language)
        lines = raw_text.splitlines()
        return OCRResult(raw_text=raw_text, lines=lines)

    def extract_lines(self, image_path: Path | str) -> Iterable[str]:
        """Return OCR output as normalized non-empty lines."""

        return self.extract_text(image_path).as_lines()
