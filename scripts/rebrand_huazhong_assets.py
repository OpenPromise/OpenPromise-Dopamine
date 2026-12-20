"""Regenerate the Huazhong Technology icon/wordmark assets (requires Pillow).

The provided 1200x1270 brand source is centered to a 1200x1200 opaque square
so every iOS app icon slot comes from one consistent crop. Internal product,
target and bundle names stay unchanged for Dopamine compatibility.
"""

from pathlib import Path
import json
import re

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "Application" / "Dopamine" / "Assets.xcassets"
SOURCE = ROOT / "branding" / "huazhong-icon-source.jpg"


def square_icon() -> Image.Image:
    source = Image.open(SOURCE).convert("RGB")
    # The supplied artwork has a little more white space above than below.
    # This 1200px crop centers the circular mark without touching any edge.
    return source.crop((0, 70, 1200, 1270))


def generate_app_icons() -> None:
    icon = square_icon()
    for folder in sorted(ASSETS.glob("AppIcon*.appiconset")):
        contents_path = folder / "Contents.json"
        contents = json.loads(contents_path.read_text(encoding="utf-8"))
        for entry in contents.get("images", []):
            size = entry.get("size", "")
            scale = entry.get("scale", "1x")
            if not size:
                continue
            points = float(size.split("x")[0])
            pixels = round(points * int(scale.rstrip("x")))
            filename = entry.get("filename")
            if not filename:
                # The original catalog leaves the 1024 marketing slot empty.
                filename = "Icon-1024.png"
                entry["filename"] = filename
            out = icon.resize((pixels, pixels), Image.Resampling.LANCZOS)
            out.save(folder / filename, "PNG", optimize=True)
        contents_path.write_text(
            json.dumps(contents, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


def generate_wordmark() -> None:
    # White wordmark on transparent, matching Dopamine's header layout: the
    # 3x/2x/1x source sizes are 810x160, 405x80 and 203x40 (same aspect).
    canvas = Image.new("RGBA", (810, 160), (255, 255, 255, 0))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 132)
    text = "桦中科技"
    spacing = 12
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = (810 - total) / 2
    for ch, width in zip(text, widths):
        bbox = draw.textbbox((0, 0), ch, font=font)
        y = (160 - (bbox[3] - bbox[1])) / 2 - bbox[1]
        draw.text((x, y), ch, font=font, fill=(255, 255, 255, 255))
        x += width + spacing
    folder = ASSETS / "Dopamine.imageset"
    for filename, size in (
        ("Dopamine@3x.png", (810, 160)),
        ("Dopamine@2x.png", (405, 80)),
        ("Dopamine.png", (203, 40)),
    ):
        canvas.resize(size, Image.Resampling.LANCZOS).save(folder / filename, "PNG", optimize=True)


def replace_visible_brand() -> None:
    """Change brand words in localized UI values, never in lookup keys or code."""
    for strings in (ROOT / "Application" / "Dopamine").glob("*.lproj/Localizable.strings"):
        output = []
        changed = False
        for line in strings.read_text(encoding="utf-8").splitlines(keepends=True):
            match = re.match(r'^(\s*"[^"]+"\s*=\s*")(.*)(";\s*)$', line)
            if not match:
                output.append(line)
                continue
            value = match.group(2).replace("Dopamine's", "桦中科技's").replace("Dopamines", "桦中科技")
            value = value.replace("Dopamine", "桦中科技")
            if value != match.group(2):
                changed = True
            output.append(match.group(1) + value + match.group(3))
        if changed:
            strings.write_text("".join(output), encoding="utf-8")


if __name__ == "__main__":
    generate_app_icons()
    generate_wordmark()
    replace_visible_brand()
    print("Huazhong icon, wordmark and localized brand values generated.")
