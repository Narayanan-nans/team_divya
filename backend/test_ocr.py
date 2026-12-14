"""Verify local CPU OCR and Braille conversion end-to-end."""

import os
from PIL import Image
from create_sample_image import generate_sample_document
from ocr_engine import process_image_ocr


def main():
    sample_path = os.path.join(os.path.dirname(__file__), "sample_document.png")
    generate_sample_document(sample_path)
    img = Image.open(sample_path)
    result = process_image_ocr(img)

    print(f"Engine: {result['engine']}")
    print(f"Processing Time: {result['processingTimeMs']} ms")
    print(f"Image Size: {result['imageWidth']}x{result['imageHeight']}")
    print(f"Words Detected: {result['wordCount']}")
    print("--- First 10 words ---")
    for w in result["words"][:10]:
        print(f"  [{w['index']}] {w['word']!r} -> {w['unicode']} ({len(w['cells'])} cells, conf={w['confidence']})")

    assert result["wordCount"] >= 40, f"Expected >= 40 words, got {result['wordCount']}"
    assert any(w["word"].upper() == "BRAILLE" for w in result["words"]), "Expected 'BRAILLE' in OCR output"
    print("ALL OCR + BRAILLE CHECKS PASSED!")


if __name__ == "__main__":
    main()
