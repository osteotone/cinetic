"""Render an editable ten-second greeting with the bundled Cinetic Studio skill."""

import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills" / "cinetic-studio" / "scripts"))
import stage
from art import Greeting
from score import compose


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", default="Hello World", help="One or two short words")
    parser.add_argument(
        "--font", type=Path, default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    )
    parser.add_argument("--output", type=Path, default="out/hello-world.mp4")
    parser.add_argument("--preview", action="store_true", help="Render a fast 640 × 360 proof")
    args = parser.parse_args()
    text = " ".join(args.text.split())
    if not 1 <= len(text.split()) <= 2 or len(text) > 24 or not text.isprintable():
        parser.error("Use one or two words, up to 24 printable characters.")
    if not args.font.is_file():
        parser.error("Install fonts-dejavu-core or supply --font with a sans serif TTF path.")
    if args.output.exists() or args.output.suffix.lower() != ".mp4":
        parser.error("Choose a new MP4 path with --output.")

    cv2.setNumThreads(1)
    w = 640 if args.preview else 1920
    shot = Greeting(args.font, text, w)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    def samples(t):
        fast = t < 0.73 or 1.8 < t < 2.43 or 5.45 < t < 6.21 or 7.13 < t < 8.77
        return 3 if fast and not args.preview else 1

    with TemporaryDirectory(dir=args.output.parent) as folder:
        picture = Path(folder) / "picture.mp4"
        stage.render(
            shot.scene,
            picture,
            10,
            w,
            w * 9 // 16,
            60,
            samples=samples,
            shutter=0.4,
            crf=16,
            threads=2,
        )
        stage.finish(picture, args.output, 10, 60, compose(), fade=0.44)
    print(f"Rendered {args.output}")


if __name__ == "__main__":
    main()
