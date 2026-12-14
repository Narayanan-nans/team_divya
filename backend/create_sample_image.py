"""Generate a clean sample document page image for testing local CPU OCR."""

import os
from PIL import Image, ImageDraw, ImageFont


def generate_sample_document(output_path: str) -> str:
    width, height = 1000, 1280
    img = Image.new("RGB", (width, height), color=(252, 250, 245))
    draw = ImageDraw.Draw(img)

    # Subtle page border
    draw.rectangle([36, 36, width - 36, height - 36], outline=(215, 210, 200), width=2)

    def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        candidates = (
            ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/calibrib.ttf"]
            if bold
            else ["C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/calibri.ttf"]
        )
        for path in candidates:
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()

    title_font = load_font(44, bold=True)
    subtitle_font = load_font(26, bold=True)
    body_font = load_font(30, bold=False)

    y = 95
    draw.text((80, y), "Braille Reader Simulation", fill=(20, 25, 35), font=title_font)
    y += 72
    draw.line([(80, y), (width - 80, y)], fill=(70, 110, 180), width=3)
    y += 38

    draw.text((80, y), "Chapter 1: Accessible Reading for Everyone", fill=(50, 75, 125), font=subtitle_font)
    y += 65

    paragraphs = [
        "Braille is a tactile writing system used by",
        "people who are blind or visually impaired.",
        "Each cell contains six raised dots arranged",
        "in two vertical columns of three dots.",
        "",
        "Local OCR runs directly on your CPU to read",
        "printed documents and convert every word",
        "into animated Braille cells in real time.",
        "",
        "Year 2026 marks a new era of offline tools",
        "that make books, notes, and pages accessible.",
    ]

    for line in paragraphs:
        if not line:
            y += 28
            continue
        draw.text((80, y), line, fill=(28, 32, 38), font=body_font)
        y += 54

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, format="PNG")
    return output_path


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "sample_document.png")
    generate_sample_document(out)
    print(f"Generated sample document at: {out}")
