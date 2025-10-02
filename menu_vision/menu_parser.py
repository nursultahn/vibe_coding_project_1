"""Parse OCR text into structured menu entries."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Sequence


@dataclass
class MenuItem:
    """Structured representation of a menu item."""

    name: str
    description: str | None = None
    price: str | None = None

    def prompt(self) -> str:
        """Return a text prompt describing the menu item."""

        parts = [self.name]
        if self.description:
            parts.append(self.description)
        if self.price:
            parts.append(f"priced at {self.price}")
        return ", ".join(parts)


class MenuParser:
    """Simple heuristic parser for menu text."""

    def parse(self, lines: Sequence[str] | Iterable[str]) -> List[MenuItem]:
        """Parse OCR lines into :class:`MenuItem` objects."""

        items: List[MenuItem] = []
        for line in lines:
            normalized = " ".join(part.strip() for part in line.split())
            if not normalized:
                continue

            name, description, price = self._split_line(normalized)
            items.append(MenuItem(name=name, description=description, price=price))
        return items

    def _split_line(self, line: str) -> tuple[str, str | None, str | None]:
        """Split a line into name, description, and price."""

        # Look for a trailing price marker
        separators = [" - ", " – ", " — ", " | "]
        for sep in separators:
            if sep in line:
                parts = [part.strip() for part in line.split(sep, maxsplit=2)]
                if len(parts) == 2:
                    name, rest = parts
                    return name, rest, None
                if len(parts) >= 3:
                    name, description, price = parts[0], parts[1], parts[2]
                    return name, description or None, price or None

        tokens = line.split()
        if tokens and tokens[-1].replace(".", "").isdigit():
            price = tokens[-1]
            name = " ".join(tokens[:-1])
            return name, None, price

        return line, None, None
