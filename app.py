"""Command line interface for generating illustrative menu images."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from menu_vision import MenuIllustrationPipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate illustrative images for menu items from a menu photo."
    )
    parser.add_argument("image", type=Path, help="Path to the menu photo")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("generated_images"),
        help="Directory where generated images will be stored",
    )
    parser.add_argument(
        "--json",
        type=Path,
        default=None,
        help="Optional path to save the structured menu as JSON",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pipeline = MenuIllustrationPipeline.from_output_dir(args.output_dir)
    result = pipeline.run(args.image)

    if args.json:
        payload = {
            "items": [
                {
                    "name": item.name,
                    "description": item.description,
                    "price": item.price,
                    "prompt": item.prompt(),
                    "image_path": str(path),
                }
                for item, path in zip(result.items, result.image_paths, strict=False)
            ]
        }
        args.json.write_text(json.dumps(payload, indent=2, ensure_ascii=False))

    print("Generated images:")
    for path in result.image_paths:
        print(path)


if __name__ == "__main__":
    main()
