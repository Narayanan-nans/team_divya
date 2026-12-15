"""Verify local CPU OCR and Braille conversion across all 6 supported languages."""

import sys
from PIL import Image

from create_sample_image import generate_all_samples
from model_manager import SUPPORTED_LANGUAGES
from ocr_engine import process_image_ocr


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    samples = generate_all_samples()

    for code, info in SUPPORTED_LANGUAGES.items():
        img = Image.open(samples[code])
        result = process_image_ocr(img, lang=code)
        print(
            f"\n=== [{code.upper()}] {info['name']} ({info['nativeName']}) — {result['brailleStandard']} ==="
        )
        print(
            f"Engine: {result['engine']} | Time: {result['processingTimeMs']} ms | Words: {result['wordCount']}"
        )
        for w in result["words"][:6]:
            print(
                f"  [{w['index']}] {w['word']!r} -> {w['unicode']} ({len(w['cells'])} cells, conf={w['confidence']})"
            )
        assert result["wordCount"] >= 20, f"[{code}] Expected >= 20 words, got {result['wordCount']}"

    print("\nALL 6 LANGUAGES OCR + BRAILLE CHECKS PASSED!")


if __name__ == "__main__":
    main()
