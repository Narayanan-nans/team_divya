"""Local CPU OCR engine powered by RapidOCR (ONNX Runtime)."""

import re
import time
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

from braille import word_to_braille

_ocr_instance: RapidOCR | None = None


def get_ocr_engine() -> RapidOCR:
    """Lazily initialize the local CPU RapidOCR model."""
    global _ocr_instance
    if _ocr_instance is None:
        _ocr_instance = RapidOCR()
    return _ocr_instance


def _box_to_rect(box: List[List[float]]) -> Tuple[float, float, float, float]:
    xs = [pt[0] for pt in box]
    ys = [pt[1] for pt in box]
    return float(min(xs)), float(min(ys)), float(max(xs)), float(max(ys))


def _sort_reading_order(
    items: List[Tuple[Tuple[float, float, float, float], str, float]]
) -> List[Tuple[Tuple[float, float, float, float], str, float]]:
    """Sort OCR boxes top-to-bottom, grouping boxes on the same line left-to-right."""
    if not items:
        return []

    # Sort roughly by vertical center first
    items_sorted = sorted(items, key=lambda it: (it[0][1] + it[0][3]) / 2.0)

    lines: List[List[Tuple[Tuple[float, float, float, float], str, float]]] = []
    for item in items_sorted:
        x1, y1, x2, y2 = item[0]
        cy = (y1 + y2) / 2.0
        placed = False
        for line in lines:
            lx1, ly1, lx2, ly2 = line[0][0]
            l_height = max(ly2 - ly1, 10.0)
            l_cy = (ly1 + ly2) / 2.0
            if abs(cy - l_cy) <= l_height * 0.65:
                line.append(item)
                placed = True
                break
        if not placed:
            lines.append([item])

    ordered: List[Tuple[Tuple[float, float, float, float], str, float]] = []
    for line in lines:
        line.sort(key=lambda it: it[0][0])
        ordered.extend(line)
    return ordered


def process_image_ocr(image: Image.Image) -> Dict[str, Any]:
    """Run local CPU OCR on a PIL Image and convert every detected word to Braille."""
    start = time.perf_counter()
    rgb_image = image.convert("RGB")
    width, height = rgb_image.size
    img_array = np.array(rgb_image)

    ocr = get_ocr_engine()
    result, _ = ocr(img_array)

    raw_items: List[Tuple[Tuple[float, float, float, float], str, float]] = []
    if result:
        for entry in result:
            box, text, score = entry[0], str(entry[1]).strip(), float(entry[2])
            if not text:
                continue
            raw_items.append((_box_to_rect(box), text, score))

    ordered_items = _sort_reading_order(raw_items)

    words_output: List[Dict[str, Any]] = []
    full_lines: List[str] = []
    word_index = 0

    for rect, line_text, confidence in ordered_items:
        full_lines.append(line_text)
        x1, y1, x2, y2 = rect
        line_width = max(x2 - x1, 1.0)
        total_len = max(len(line_text), 1)

        # Split line into word tokens while preserving character spans for bbox interpolation
        for match in re.finditer(r"\S+", line_text):
            token = match.group(0)
            start_ratio = match.start() / total_len
            end_ratio = match.end() / total_len
            wx1 = x1 + line_width * start_ratio
            wx2 = x1 + line_width * end_ratio

            braille_data = word_to_braille(token)
            if not braille_data["cells"]:
                continue

            words_output.append(
                {
                    "index": word_index,
                    "word": token,
                    "unicode": braille_data["unicode"],
                    "cells": braille_data["cells"],
                    "confidence": round(confidence, 3),
                    "bbox": {
                        "x": round(wx1 / width, 4),
                        "y": round(y1 / height, 4),
                        "w": round(max(wx2 - wx1, 1.0) / width, 4),
                        "h": round(max(y2 - y1, 1.0) / height, 4),
                    },
                }
            )
            word_index += 1

    elapsed_ms = round((time.perf_counter() - start) * 1000.0, 1)

    return {
        "engine": "RapidOCR ONNXRuntime (CPU)",
        "processingTimeMs": elapsed_ms,
        "imageWidth": width,
        "imageHeight": height,
        "fullText": "\n".join(full_lines),
        "wordCount": len(words_output),
        "words": words_output,
    }
