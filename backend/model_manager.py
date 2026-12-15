"""Manage lightweight local CPU ONNX OCR recognition models for multiple languages."""

import os
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

import yaml

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
MONKT_BASE_URL = "https://huggingface.co/monkt/paddleocr-onnx/resolve/main/languages"
PPOCRV5_REPOS: Dict[str, str] = {
    "hindi_v5": "https://huggingface.co/PaddlePaddle/devanagari_PP-OCRv5_mobile_rec_onnx/resolve/main",
    "tamil_v5": "https://huggingface.co/PaddlePaddle/ta_PP-OCRv5_mobile_rec_onnx/resolve/main",
}

SUPPORTED_LANGUAGES: Dict[str, Dict[str, Any]] = {
    "en": {
        "code": "en",
        "name": "English",
        "nativeName": "English",
        "brailleStandard": "Unified English Braille (UEB Grade-1)",
        "ocrScript": "bundled",
        "speechLang": "en-US",
        "sampleFile": "sample_en.png",
    },
    "fr": {
        "code": "fr",
        "name": "French",
        "nativeName": "Français",
        "brailleStandard": "French Braille (Code Braille Français)",
        "ocrScript": "latin",
        "speechLang": "fr-FR",
        "sampleFile": "sample_fr.png",
    },
    "es": {
        "code": "es",
        "name": "Spanish",
        "nativeName": "Español",
        "brailleStandard": "Spanish Braille (Braille Español)",
        "ocrScript": "latin",
        "speechLang": "es-ES",
        "sampleFile": "sample_es.png",
    },
    "de": {
        "code": "de",
        "name": "German",
        "nativeName": "Deutsch",
        "brailleStandard": "German Braille (Deutsche Brailleschrift)",
        "ocrScript": "latin",
        "speechLang": "de-DE",
        "sampleFile": "sample_de.png",
    },
    "hi": {
        "code": "hi",
        "name": "Hindi",
        "nativeName": "हिन्दी",
        "brailleStandard": "Bharati Braille (Devanagari)",
        "ocrScript": "hindi_v5",
        "speechLang": "hi-IN",
        "sampleFile": "sample_hi.png",
    },
    "ta": {
        "code": "ta",
        "name": "Tamil",
        "nativeName": "தமிழ்",
        "brailleStandard": "Bharati Braille (Tamil)",
        "ocrScript": "tamil_v5",
        "speechLang": "ta-IN",
        "sampleFile": "sample_ta.png",
    },
}


def list_languages() -> List[Dict[str, Any]]:
    """Return metadata for all supported languages."""
    return [
        {
            "code": info["code"],
            "name": info["name"],
            "nativeName": info["nativeName"],
            "brailleStandard": info["brailleStandard"],
            "speechLang": info["speechLang"],
            "ocrScript": info["ocrScript"],
        }
        for info in SUPPORTED_LANGUAGES.values()
    ]


def get_language_info(lang: str) -> Dict[str, Any]:
    code = (lang or "en").strip().lower()
    if code not in SUPPORTED_LANGUAGES:
        raise ValueError(
            f"Unsupported language '{lang}'. Supported: {', '.join(SUPPORTED_LANGUAGES.keys())}"
        )
    return SUPPORTED_LANGUAGES[code]


def _download_file(url: str, dest: str) -> None:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp_dest = dest + ".tmp"
    req = urllib.request.Request(url, headers={"User-Agent": "BrailleVisionStudio/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp_dest, "wb") as out:
        while True:
            chunk = resp.read(1024 * 128)
            if not chunk:
                break
            out.write(chunk)
    os.replace(tmp_dest, dest)


def _extract_dict_from_yml(yml_path: str, dict_path: str) -> None:
    with open(yml_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    chars = (cfg.get("PostProcess") or {}).get("character_dict") or []
    if not chars:
        raise ValueError(f"No PostProcess.character_dict found in {yml_path}")
    with open(dict_path, "w", encoding="utf-8") as out:
        for ch in chars:
            out.write(f"{ch}\n")


def ensure_script_model(ocr_script: str) -> Tuple[Optional[str], Optional[str]]:
    """Ensure ONNX rec model and dictionary exist locally for the given script.

    Returns (rec_model_path, rec_keys_path), or (None, None) for the bundled model.
    """
    if ocr_script == "bundled":
        return None, None

    script_dir = os.path.join(MODELS_DIR, ocr_script)
    rec_path = os.path.join(script_dir, "rec.onnx")
    dict_path = os.path.join(script_dir, "dict.txt")

    if ocr_script in PPOCRV5_REPOS:
        base_url = PPOCRV5_REPOS[ocr_script]
        yml_path = os.path.join(script_dir, "inference.yml")
        if not os.path.exists(rec_path):
            print(f"Downloading PP-OCRv5 CPU recognition model for '{ocr_script}'...")
            _download_file(f"{base_url}/inference.onnx", rec_path)
        if not os.path.exists(dict_path):
            print(f"Downloading PP-OCRv5 config & dictionary for '{ocr_script}'...")
            _download_file(f"{base_url}/inference.yml", yml_path)
            _extract_dict_from_yml(yml_path, dict_path)
        return rec_path, dict_path

    if not os.path.exists(rec_path):
        url = f"{MONKT_BASE_URL}/{ocr_script}/rec.onnx"
        print(f"Downloading CPU OCR recognition model for '{ocr_script}'...")
        _download_file(url, rec_path)

    if not os.path.exists(dict_path):
        url = f"{MONKT_BASE_URL}/{ocr_script}/dict.txt"
        print(f"Downloading character dictionary for '{ocr_script}'...")
        _download_file(url, dict_path)

    return rec_path, dict_path
