"""Generate clean sample document page images for all 6 supported languages."""

import json
import os
import subprocess
import sys
from typing import Dict, List

from PIL import Image, ImageDraw, ImageFont

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "samples")

SAMPLE_DOCUMENTS: Dict[str, Dict[str, object]] = {
    "en": {
        "title": "Braille Reader Simulation",
        "subtitle": "Chapter 1: Accessible Reading for Everyone",
        "lines": [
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
        ],
        "use_windows_gdi": False,
    },
    "fr": {
        "title": "Simulation de Lecture Braille",
        "subtitle": "Chapitre 1 : Lecture Accessible en Français",
        "lines": [
            "Le braille est un système tactile créé",
            "pour les personnes aveugles ou malvoyantes.",
            "Chaque cellule possède six points en relief",
            "disposés en deux colonnes de trois points.",
            "",
            "La reconnaissance locale fonctionne sur CPU",
            "pour lire chaque page imprimée et convertir",
            "les mots avec accents comme été, école et ça.",
            "",
            "En 2026, les outils hors ligne rendent les",
            "livres et documents accessibles à tous.",
        ],
        "use_windows_gdi": False,
    },
    "es": {
        "title": "Simulación de Lector Braille",
        "subtitle": "Capítulo 1: Lectura Accesible en Español",
        "lines": [
            "El braille es un sistema táctil creado para",
            "personas ciegas o con baja visión.",
            "Cada celda tiene seis puntos en relieve",
            "organizados en dos columnas verticales.",
            "",
            "El OCR local funciona en tu CPU para leer",
            "documentos impresos y convertir palabras",
            "como niño, página, información y educación.",
            "",
            "¿Listo para explorar? En 2026 la tecnología",
            "hace cada libro más fácil y accesible.",
        ],
        "use_windows_gdi": False,
    },
    "de": {
        "title": "Braille-Leser Simulation",
        "subtitle": "Kapitel 1: Barrierefreies Lesen auf Deutsch",
        "lines": [
            "Die Brailleschrift ist ein taktiles System",
            "für blinde und sehbehinderte Menschen.",
            "Jede Zelle besteht aus sechs erhabenen",
            "Punkten in zwei senkrechten Spalten.",
            "",
            "Lokale Texterkennung läuft direkt auf der",
            "CPU und übersetzt Wörter wie Bücher, Straße,",
            "Größe und Übung sofort in Brailleschrift.",
            "",
            "Im Jahr 2026 machen lokale Werkzeuge",
            "Dokumente und Seiten für alle zugänglich.",
        ],
        "use_windows_gdi": False,
    },
    "hi": {
        "title": "ब्रेल रीडर सिमुलेशन",
        "subtitle": "अध्याय 1: सभी के लिए सुलभ पठन",
        "lines": [
            "ब्रेल एक स्पर्श लेखन प्रणाली है जिसे",
            "दृष्टिबाधित लोगों के लिए बनाया गया है।",
            "प्रत्येक सेल में छह उभरे हुए बिंदु होते हैं",
            "जो दो स्तंभों में व्यवस्थित रहते हैं।",
            "",
            "लोकल ओसीआर सीधे आपके सीपीयू पर चलता है",
            "और छपे हुए पन्नों से हर शब्द पढ़कर",
            "उसे भारती ब्रेल में बदल देता है।",
            "",
            "भारत 2026 में शिक्षा और किताबों को",
            "हर व्यक्ति के लिए आसान बना रहा है।",
        ],
        "use_windows_gdi": True,
        "font_family": "Nirmala UI",
    },
    "ta": {
        "title": "பிரெய்லி வாசிப்பு சிமுலேஷன்",
        "subtitle": "அத்தியாயம் 1: அனைவருக்கும் எளிய வாசிப்பு",
        "lines": [
            "பிரெய்லி என்பது பார்வையற்ற மக்களுக்காக",
            "உருவாக்கப்பட்ட தொடு எழுத்து முறையாகும்.",
            "ஒவ்வொரு கட்டத்திலும் ஆறு உயர்ந்த புள்ளிகள்",
            "இரண்டு செங்குத்து வரிசைகளில் இருக்கும்.",
            "",
            "உள்ளூர் ஓசிஆர் உங்கள் கணினி சிபியுவில்",
            "இயங்கி அச்சிடப்பட்ட பக்கங்களை படித்து",
            "ஒவ்வொரு சொல்லையும் பிரெய்லியாக மாற்றும்.",
            "",
            "தமிழ் 2026 கல்வியையும் புத்தகங்களையும்",
            "அனைவருக்கும் எளிதாக கிடைக்க செய்கிறது.",
        ],
        "use_windows_gdi": True,
        "font_family": "Nirmala UI",
    },
}


def _render_with_pillow(output_path: str, title: str, subtitle: str, lines: List[str]) -> str:
    width, height = 1000, 1240
    img = Image.new("RGB", (width, height), color=(252, 250, 245))
    draw = ImageDraw.Draw(img)
    draw.rectangle([36, 36, width - 36, height - 36], outline=(215, 210, 200), width=2)

    def load_font(size: int, bold: bool = False):
        candidates = (
            ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/calibrib.ttf"]
            if bold
            else ["C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/calibri.ttf"]
        )
        for path in candidates:
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()

    title_font = load_font(42, bold=True)
    subtitle_font = load_font(25, bold=True)
    body_font = load_font(30, bold=False)

    y = 90
    draw.text((80, y), title, fill=(20, 25, 35), font=title_font)
    y += 70
    draw.line([(80, y), (width - 80, y)], fill=(70, 110, 180), width=3)
    y += 36
    draw.text((80, y), subtitle, fill=(50, 75, 125), font=subtitle_font)
    y += 64

    for line in lines:
        if not line:
            y += 26
            continue
        draw.text((80, y), line, fill=(28, 32, 38), font=body_font)
        y += 54

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, format="PNG")
    return output_path


def _render_with_windows_gdi(
    output_path: str,
    title: str,
    subtitle: str,
    lines: List[str],
    font_family: str = "Nirmala UI",
) -> str:
    """Render Indic scripts (Hindi/Tamil) with native Windows GDI+ complex-script shaping."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    payload_path = output_path + ".json"
    with open(payload_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "outputPath": os.path.abspath(output_path),
                "title": title,
                "subtitle": subtitle,
                "lines": lines,
                "fontFamily": font_family,
            },
            f,
            ensure_ascii=False,
        )

    ps_script = r"""
Add-Type -AssemblyName System.Drawing
$data = Get-Content -Path $env:BRAILLE_PAYLOAD_PATH -Raw -Encoding UTF8 | ConvertFrom-Json
$w = 1040; $h = 1280
$bmp = New-Object System.Drawing.Bitmap($w, $h)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.Clear([System.Drawing.Color]::FromArgb(252, 250, 245))

$borderPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(215, 210, 200), 2)
$g.DrawRectangle($borderPen, 36, 36, $w - 72, $h - 72)

$fontName = $data.fontFamily
$titleFont = New-Object System.Drawing.Font($fontName, 30, [System.Drawing.FontStyle]::Bold)
$subFont = New-Object System.Drawing.Font($fontName, 19, [System.Drawing.FontStyle]::Bold)
$bodyFont = New-Object System.Drawing.Font($fontName, 21, [System.Drawing.FontStyle]::Regular)

$titleBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(20, 25, 35))
$subBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(50, 75, 125))
$bodyBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(28, 32, 38))
$linePen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(70, 110, 180), 3)

$y = 85
$g.DrawString($data.title, $titleFont, $titleBrush, 78, $y)
$y += 74
$g.DrawLine($linePen, 78, $y, $w - 78, $y)
$y += 32
$g.DrawString($data.subtitle, $subFont, $subBrush, 78, $y)
$y += 66

foreach ($ln in $data.lines) {
    if ([string]::IsNullOrWhiteSpace($ln)) {
        $y += 28
        continue
    }
    $g.DrawString($ln, $bodyFont, $bodyBrush, 78, $y)
    $y += 58
}

$bmp.Save($data.outputPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
"""
    env = os.environ.copy()
    env["BRAILLE_PAYLOAD_PATH"] = os.path.abspath(payload_path)
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(res.stderr or res.stdout)
    finally:
        if os.path.exists(payload_path):
            os.remove(payload_path)
    return output_path


def get_sample_path(lang: str = "en") -> str:
    code = (lang or "en").strip().lower()
    if code not in SAMPLE_DOCUMENTS:
        code = "en"
    return os.path.join(SAMPLES_DIR, f"sample_{code}.png")


def generate_sample_document(output_path: str | None = None, lang: str = "en") -> str:
    code = (lang or "en").strip().lower()
    if code not in SAMPLE_DOCUMENTS:
        code = "en"
    doc = SAMPLE_DOCUMENTS[code]
    dest = output_path or get_sample_path(code)

    if doc.get("use_windows_gdi") and sys.platform == "win32":
        return _render_with_windows_gdi(
            dest,
            str(doc["title"]),
            str(doc["subtitle"]),
            list(doc["lines"]),  # type: ignore[arg-type]
            str(doc.get("font_family", "Nirmala UI")),
        )

    return _render_with_pillow(
        dest,
        str(doc["title"]),
        str(doc["subtitle"]),
        list(doc["lines"]),  # type: ignore[arg-type]
    )


def generate_all_samples() -> Dict[str, str]:
    paths: Dict[str, str] = {}
    for code in SAMPLE_DOCUMENTS:
        paths[code] = generate_sample_document(get_sample_path(code), lang=code)
    return paths


if __name__ == "__main__":
    generated = generate_all_samples()
    for code, path in generated.items():
        print(f"Generated [{code}] sample document at: {path}")
