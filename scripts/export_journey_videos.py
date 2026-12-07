#!/usr/bin/env python3
"""Render user-journey walkthrough MP4s from journeys.json (requires Pillow + ffmpeg).

Output: docs/user-journey/videos/<id>.mp4
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
JOURNEYS = REPO / "docs/user-journey/animations/journeys.json"
OUT_DIR = REPO / "docs/user-journey/videos"
W, H = 1280, 720
SEC_PER_STEP = 4
FPS = 30

NAV_LABELS = [
    "Trading",
    "Paper trading trend",
    "Pattern backtest",
    "Recommendations",
    "Mid day recommendation analysis",
    "Analysis & EOD",
    "Pattern definitions",
]


def _load_font(size: int):
    from PIL import ImageFont

    for name in (
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "arial.ttf",
    ):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_frame(
    journey_title: str,
    step_i: int,
    step_total: int,
    nav_active: str,
    step_title: str,
    step_body: str,
) -> "Image.Image":
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), (14, 17, 23))
    draw = ImageDraw.Draw(img)
    font_title = _load_font(28)
    font_h = _load_font(22)
    font_b = _load_font(18)
    font_s = _load_font(15)
    font_nav = _load_font(14)

    # Sidebar
    draw.rectangle([0, 0, 280, H], fill=(38, 40, 48))
    draw.text((20, 24), "Navigate", fill=(163, 168, 180), font=font_s)
    y = 56
    for label in NAV_LABELS:
        active = label == nav_active
        if active:
            draw.rectangle([12, y - 4, 268, y + 22], fill=(60, 30, 30))
        dot_color = (255, 75, 75) if active else (163, 168, 180)
        draw.ellipse([20, y + 4, 32, y + 16], outline=dot_color, fill=dot_color if active else (38, 40, 48))
        draw.text((40, y), label[:28], fill=(250, 250, 250) if active else (163, 168, 180), font=font_nav)
        y += 28

    # Main
    x0 = 300
    draw.text((x0, 32), journey_title, fill=(250, 250, 250), font=font_title)
    draw.text((x0, 78), f"Step {step_i + 1} of {step_total}", fill=(163, 168, 180), font=font_s)
    draw.text((x0, 108), step_title, fill=(250, 250, 250), font=font_h)

    body_y = 148
    max_w = W - x0 - 40
    words = step_body.split()
    line, lines = [], []
    for w in words:
        test = " ".join(line + [w])
        bbox = draw.textbbox((0, 0), test, font=font_b)
        if bbox[2] - bbox[0] > max_w and line:
            lines.append(" ".join(line))
            line = [w]
        else:
            line.append(w)
    if line:
        lines.append(" ".join(line))
    for ln in lines[:6]:
        draw.text((x0, body_y), ln, fill=(163, 168, 180), font=font_b)
        body_y += 26

    draw.rectangle([x0, 320, W - 40, H - 80], outline=(61, 64, 72), fill=(26, 29, 36))
    draw.text((x0 + 16, 340), "testnse.streamlit.app", fill=(77, 166, 255), font=font_s)

    # Progress
    pw = W - x0 - 40
    filled = int(pw * (step_i + 1) / step_total)
    draw.rectangle([x0, H - 48, x0 + pw, H - 44], fill=(61, 64, 72))
    draw.rectangle([x0, H - 48, x0 + filled, H - 44], fill=(255, 75, 75))

    return img


def journey_to_mp4(journey: dict, dest: Path) -> None:
    from PIL import Image

    steps = journey["steps"]
    navs = journey["nav"]
    if len(steps) != len(navs):
        raise ValueError(f"{journey['id']}: steps/nav length mismatch")

    frames_dir = Path(tempfile.mkdtemp(prefix="journey_frames_"))
    try:
        frame_paths: list[Path] = []
        idx = 0
        for i, (title, body) in enumerate(steps):
            im = render_frame(
                journey["title"],
                i,
                len(steps),
                navs[i],
                title,
                body,
            )
            for _ in range(SEC_PER_STEP * FPS):
                p = frames_dir / f"frame_{idx:06d}.png"
                im.save(p)
                frame_paths.append(p)
                idx += 1

        dest.parent.mkdir(parents=True, exist_ok=True)
        pattern = str(frames_dir / "frame_%06d.png")
        cmd = [
            "ffmpeg",
            "-y",
            "-framerate",
            str(FPS),
            "-i",
            pattern,
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(dest),
        ]
        subprocess.run(cmd, check=True, capture_output=True)
    finally:
        shutil.rmtree(frames_dir, ignore_errors=True)


def main() -> int:
    if shutil.which("ffmpeg") is None:
        print("ffmpeg not found — install ffmpeg or use HTML walkthroughs in docs/user-journey/animations/", file=sys.stderr)
        return 1
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        print("Install Pillow: pip install Pillow", file=sys.stderr)
        return 1

    data = json.loads(JOURNEYS.read_text(encoding="utf-8"))
    for j in data["journeys"]:
        out = OUT_DIR / f"{j['id']}.mp4"
        print(f"Rendering {out.name} …")
        journey_to_mp4(j, out)
        print(f"  → {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())