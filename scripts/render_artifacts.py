#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artifacts"
LOGS = ART / "logs"
SHOTS = ART / "screenshots"
VIDEO = ART / "videos"


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in [
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Supplemental/Courier New.ttf",
    ]:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def render_text_image(title: str, text: str, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    width, height = 1600, 900
    bg = (18, 21, 27)
    fg = (230, 238, 247)
    accent = (95, 200, 255)

    img = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(img)
    title_font = _font(38)
    body_font = _font(22)

    draw.text((50, 30), title, fill=accent, font=title_font)

    max_chars = 115
    wrapped_lines: list[str] = []
    for line in text.splitlines():
        wrapped = textwrap.wrap(line, width=max_chars) or [""]
        wrapped_lines.extend(wrapped)

    y = 100
    line_height = 30
    max_lines = (height - y - 40) // line_height
    for line in wrapped_lines[:max_lines]:
        draw.text((50, y), line, fill=fg, font=body_font)
        y += line_height

    if len(wrapped_lines) > max_lines:
        draw.text((50, height - 35), "...truncated for screenshot", fill=(255, 180, 110), font=body_font)

    img.save(out_path)


def main() -> None:
    SHOTS.mkdir(parents=True, exist_ok=True)
    VIDEO.mkdir(parents=True, exist_ok=True)

    targets = [
        ("Smoke Summary", LOGS / "smoke_summary.log", SHOTS / "01_smoke_summary.png"),
        ("Pytest Results", LOGS / "pytest.log", SHOTS / "02_pytest.png"),
        ("Validation Results", LOGS / "validation.log", SHOTS / "03_validation.png"),
        ("Generated Data Validation", LOGS / "validation_generated.log", SHOTS / "04_generated_validation.png"),
    ]

    for title, src, out in targets:
        content = src.read_text(encoding="utf-8") if src.exists() else f"Missing file: {src}"
        render_text_image(title, content, out)

    # Create a short slideshow video from screenshots.
    images = sorted(SHOTS.glob("*.png"))
    if images:
        list_file = VIDEO / "ffmpeg_input.txt"
        with list_file.open("w", encoding="utf-8") as f:
            for image in images:
                f.write(f"file '{image.as_posix()}'\n")
                f.write("duration 2\n")
            f.write(f"file '{images[-1].as_posix()}'\n")

        mp4 = VIDEO / "smoke_test_walkthrough.mp4"
        cmd = [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_file),
            "-vf",
            "fps=30,format=yuv420p",
            str(mp4),
        ]
        subprocess.run(cmd, check=True)
        list_file.unlink(missing_ok=True)

    print("Artifacts rendered under: artifacts")


if __name__ == "__main__":
    main()
