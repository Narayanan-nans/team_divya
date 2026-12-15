"""Local CPU multi-language OCR engine powered by RapidOCR (ONNX Runtime)."""

import re
import time
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

from braille import word_to_braille
from model_manager import ensure_script_model, get_language_info

_ocr_engines: Dict[str, RapidOCR] = {}


def get_ocr_engine(lang: str = "en") -> RapidOCR:
    """Lazily initialize and cache the local CPU RapidOCR model for a language's script."""
    info = get_language_info(lang)
    script = info["ocrScript"]

    if script not in _ocr_engines:
        rec_path, dict_path = ensure_script_model(script)
        if rec_path and dict_path:
            _ocr_engines[script] = RapidOCR(
                rec_model_path=rec_path,
                rec_keys_path=dict_path,
            )
        else:
            _ocr_engines[script] = RapidOCR()
    return _ocr_engines[script]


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

    items_sorted = sorted(items, key=lambda it: (it[0][1] + it[0][3]) / 2.0)

    lines: List[List[Tuple[Tuple[float, float, float, float], str, float]]] = []
    for item in items_sorted:
        x1, y1, x2, y2 = item[0]
        cy = (y1 + y2) / 2.0
        placed = False
        for line in lines:
            _, ly1, _, ly2 = line[0][0]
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


def _split_line_into_word_rects(
    img_array: np.ndarray,
    rect: Tuple[float, float, float, float],
    gap_ratio: float = 0.15,
) -> List[Tuple[float, float, float, float]]:
    """Split a detected text-line box into individual word boxes using column ink projection."""
    h_img, w_img = img_array.shape[:2]
    x1 = max(0, int(round(rect[0])))
    y1 = max(0, int(round(rect[1])))
    x2 = min(w_img, int(round(rect[2])))
    y2 = min(h_img, int(round(rect[3])))

    if x2 - x1 < 8 or y2 - y1 < 6:
        return [rect]

    crop = img_array[y1:y2, x1:x2]
    # Convert to grayscale
    gray = (0.299 * crop[:, :, 0] + 0.587 * crop[:, :, 1] + 0.114 * crop[:, :, 2]).astype(
        np.float32
    )
    bg = float(np.percentile(gray, 90))
    fg = float(np.percentile(gray, 5))
    if bg - fg < 20.0:
        return [rect]

    thresh = bg - 0.35 * (bg - fg)
    ink_mask = gray < thresh
    col_has_ink = ink_mask.any(axis=0)

    line_h = max(y2 - y1, 12)
    min_gap = max(5, int(round(line_h * gap_ratio)))

    # Find contiguous ink runs separated by gaps >= min_gap
    word_rects: List[Tuple[float, float, float, float]] = []
    n_cols = len(col_has_ink)
    in_word = False
    word_start = 0
    gap_count = 0

    for col in range(n_cols):
        if col_has_ink[col]:
            if not in_word:
                word_start = col
                in_word = True
            gap_count = 0
        else:
            if in_word:
                gap_count += 1
                if gap_count >= min_gap:
                    word_end = col - gap_count + 1
                    if word_end - word_start >= 4:
                        pad_x = 3
                        wx1 = float(max(0, x1 + word_start - pad_x))
                        wx2 = float(min(w_img, x1 + word_end + pad_x))
                        word_rects.append((wx1, float(y1), wx2, float(y2)))
                    in_word = False
                    gap_count = 0

    if in_word:
        word_end = n_cols - gap_count
        if word_end - word_start >= 4:
            pad_x = 3
            wx1 = float(max(0, x1 + word_start - pad_x))
            wx2 = float(min(w_img, x1 + word_end + pad_x))
            word_rects.append((wx1, float(y1), wx2, float(y2)))

    return word_rects if word_rects else [rect]


def process_image_ocr(image: Image.Image, lang: str = "en") -> Dict[str, Any]:
    """Run local CPU OCR on a PIL Image in the selected language and convert words to Braille."""
    lang_info = get_language_info(lang)
    lang_code = lang_info["code"]
    ocr_script = lang_info["ocrScript"]

    start = time.perf_counter()
    rgb_image = image.convert("RGB")
    orig_w, orig_h = rgb_image.size

    # Upscale small/low-resolution images cleanly so fine diacritics & matras are crisp
    if max(orig_w, orig_h) < 1000:
        scale = min(2.0, 1200.0 / max(orig_w, orig_h))
        rgb_image = rgb_image.resize(
            (int(round(orig_w * scale)), int(round(orig_h * scale))),
            Image.Resampling.LANCZOS,
        )

    width, height = rgb_image.size
    img_array = np.array(rgb_image)

    ocr = get_ocr_engine(lang_code)
    # Disable 180-degree angle classifier for non-Latin scripts where top bars (e.g. Devanagari shirorekha)
    # can be misclassified as upside-down lines.
    use_cls = ocr_script not in {"hindi_v5", "tamil_v5", "hindi", "tamil"}
    result, _ = ocr(img_array, use_cls=use_cls)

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

    # Indic PP-OCRv3 models (Hindi/Tamil) do not emit spaces; segment line crops into words first
    use_word_crop_rec = ocr_script in {"hindi", "tamil"}

    for rect, line_text, confidence in ordered_items:
        if use_word_crop_rec:
            gap_ratio = 0.21 if ocr_script == "tamil" else 0.15
            sub_rects = _split_line_into_word_rects(img_array, rect, gap_ratio=gap_ratio)
            line_tokens: List[str] = []
            for wrect in sub_rects:
                wx1, wy1, wx2, wy2 = wrect
                pad_y = 4
                cy1 = max(0, int(round(wy1)) - pad_y)
                cy2 = min(height, int(round(wy2)) + pad_y)
                cx1 = max(0, int(round(wx1)))
                cx2 = min(width, int(round(wx2)))
                if cx2 <= cx1 or cy2 <= cy1:
                    continue

                wcrop = img_array[cy1:cy2, cx1:cx2]
                rec_res, _ = ocr(wcrop, use_det=False, use_cls=False, use_rec=True)
                if not rec_res:
                    continue
                token = str(rec_res[0][0]).strip()
                wconf = float(rec_res[0][1])
                if not token:
                    continue

                braille_data = word_to_braille(token, lang=lang_code)
                if not braille_data["cells"]:
                    continue

                line_tokens.append(token)
                words_output.append(
                    {
                        "index": word_index,
                        "word": token,
                        "unicode": braille_data["unicode"],
                        "cells": braille_data["cells"],
                        "confidence": round(wconf, 3),
                        "bbox": {
                            "x": round(wx1 / width, 4),
                            "y": round(wy1 / height, 4),
                            "w": round(max(wx2 - wx1, 1.0) / width, 4),
                            "h": round(max(wy2 - wy1, 1.0) / height, 4),
                        },
                    }
                )
                word_index += 1

            if line_tokens:
                full_lines.append(" ".join(line_tokens))
            continue

        full_lines.append(line_text)
        x1, y1, x2, y2 = rect
        line_width = max(x2 - x1, 1.0)
        total_len = max(len(line_text), 1)

        for match in re.finditer(r"\S+", line_text):
            token = match.group(0)
            start_ratio = match.start() / total_len
            end_ratio = match.end() / total_len
            wx1 = x1 + line_width * start_ratio
            wx2 = x1 + line_width * end_ratio

            braille_data = word_to_braille(token, lang=lang_code)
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
        "engine": f"RapidOCR ONNXRuntime CPU ({lang_info['ocrScript']})",
        "language": lang_code,
        "languageName": lang_info["name"],
        "brailleStandard": lang_info["brailleStandard"],
        "speechLang": lang_info["speechLang"],
        "processingTimeMs": elapsed_ms,
        "imageWidth": width,
        "imageHeight": height,
        "fullText": "\n".join(full_lines),
        "wordCount": len(words_output),
        "words": words_output,
    }
