"""Benchmark OCR accuracy (character similarity and exact word match) across all 6 languages."""

import sys
from difflib import SequenceMatcher
from PIL import Image

from create_sample_image import SAMPLE_DOCUMENTS, get_sample_path
from ocr_engine import process_image_ocr


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    scores = []
    for code, doc in SAMPLE_DOCUMENTS.items():
        gt_lines = [str(doc["title"]), str(doc["subtitle"])] + [
            str(l) for l in doc["lines"] if l  # type: ignore[union-attr]
        ]
        gt = " ".join(gt_lines)
        gt_words = gt.split()

        res = process_image_ocr(Image.open(get_sample_path(code)), lang=code)
        pred_words = [w["word"] for w in res["words"]]
        pred = " ".join(pred_words)

        char_sim = SequenceMatcher(None, gt, pred).ratio() * 100.0
        word_sim = SequenceMatcher(None, gt_words, pred_words).ratio() * 100.0
        scores.append((code, char_sim, word_sim, res["processingTimeMs"]))

        print(
            f"[{code.upper()}] char_acc={char_sim:5.1f}% | word_acc={word_sim:5.1f}% | "
            f"gt_w={len(gt_words)} pred_w={len(pred_words)} | {res['processingTimeMs']} ms"
        )
        print(f"  GT  : {gt[:130]}")
        print(f"  PRED: {pred[:130]}")

    avg_char = sum(s[1] for s in scores) / len(scores)
    avg_word = sum(s[2] for s in scores) / len(scores)
    print(f"\nAVERAGE: char_acc={avg_char:.1f}% | word_acc={avg_word:.1f}%")


if __name__ == "__main__":
    main()
