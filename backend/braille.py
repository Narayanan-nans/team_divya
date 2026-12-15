"""Multi-language 6-dot tactile Braille converter (EN, FR, ES, DE, HI, TA)."""

from typing import Any, Dict, List

# Base Latin alphabet (shared across EN, FR, ES, DE)
LATIN_LETTER_DOTS: Dict[str, List[int]] = {
    "a": [1],
    "b": [1, 2],
    "c": [1, 4],
    "d": [1, 4, 5],
    "e": [1, 5],
    "f": [1, 2, 4],
    "g": [1, 2, 4, 5],
    "h": [1, 2, 5],
    "i": [2, 4],
    "j": [2, 4, 5],
    "k": [1, 3],
    "l": [1, 2, 3],
    "m": [1, 3, 4],
    "n": [1, 3, 4, 5],
    "o": [1, 3, 5],
    "p": [1, 2, 3, 4],
    "q": [1, 2, 3, 4, 5],
    "r": [1, 2, 3, 5],
    "s": [2, 3, 4],
    "t": [2, 3, 4, 5],
    "u": [1, 3, 6],
    "v": [1, 2, 3, 6],
    "w": [2, 4, 5, 6],
    "x": [1, 3, 4, 6],
    "y": [1, 3, 4, 5, 6],
    "z": [1, 3, 5, 6],
}

# Language-specific accented Latin Braille tables
FRENCH_EXTRA_DOTS: Dict[str, List[int]] = {
    "é": [1, 2, 3, 4, 5, 6],
    "è": [2, 3, 4, 6],
    "ê": [1, 2, 6],
    "ë": [1, 2, 4, 6],
    "à": [1, 2, 3, 5, 6],
    "â": [1, 6],
    "ç": [1, 2, 3, 4, 6],
    "î": [1, 4, 6],
    "ï": [1, 2, 4, 5, 6],
    "ô": [1, 4, 5, 6],
    "ù": [2, 3, 4, 5, 6],
    "û": [1, 5, 6],
    "ü": [1, 2, 5, 6],
    "œ": [2, 4, 6],
    "«": [2, 3, 5, 6],
    "»": [2, 3, 5, 6],
}

SPANISH_EXTRA_DOTS: Dict[str, List[int]] = {
    "á": [1, 2, 3, 5, 6],
    "é": [2, 3, 4, 6],
    "í": [3, 4],
    "ó": [3, 4, 6],
    "ú": [2, 3, 4, 5, 6],
    "ü": [1, 2, 5, 6],
    "ñ": [1, 2, 4, 5, 6],
    "¿": [2, 6],
    "¡": [2, 3, 5],
}

GERMAN_EXTRA_DOTS: Dict[str, List[int]] = {
    "ä": [3, 4, 5],
    "ö": [2, 4, 6],
    "ü": [1, 2, 5, 6],
    "ß": [2, 3, 4, 6],
}

# Bharati Braille — Hindi (Devanagari)
HINDI_DOTS: Dict[str, List[int]] = {
    # Independent vowels
    "अ": [1],
    "आ": [3, 4, 5],
    "इ": [2, 4],
    "ई": [3, 5],
    "उ": [1, 3, 6],
    "ऊ": [1, 2, 5, 6],
    "ऋ": [1, 2, 3, 5],
    "ए": [1, 5],
    "ऐ": [3, 4],
    "ओ": [1, 3, 5],
    "औ": [2, 4, 6],
    # Dependent vowel signs (matras)
    "ा": [3, 4, 5],
    "ि": [2, 4],
    "ी": [3, 5],
    "ु": [1, 3, 6],
    "ू": [1, 2, 5, 6],
    "ृ": [1, 2, 3, 5],
    "े": [1, 5],
    "ै": [3, 4],
    "ो": [1, 3, 5],
    "ौ": [2, 4, 6],
    # Modifiers
    "ं": [5, 6],      # Anusvara
    "ँ": [3],         # Chandrabindu
    "ः": [6],         # Visarga
    "्": [4],         # Halant / Virama
    "़": [5],         # Nukta
    # Consonants
    "क": [1, 3],
    "ख": [4, 6],
    "ग": [1, 2, 4, 5],
    "घ": [1, 2, 6],
    "ङ": [3, 4, 6],
    "च": [1, 4],
    "छ": [1, 6],
    "ज": [2, 4, 5],
    "झ": [3, 5, 6],
    "ञ": [2, 5],
    "ट": [2, 3, 4, 5, 6],
    "ठ": [2, 4, 5, 6],
    "ड": [1, 2, 4, 6],
    "ढ": [1, 2, 3, 4, 5, 6],
    "ण": [3, 4, 5, 6],
    "त": [2, 3, 4, 5],
    "थ": [1, 4, 5, 6],
    "द": [1, 4, 5],
    "ध": [2, 3, 4, 6],
    "न": [1, 3, 4, 5],
    "प": [1, 2, 3, 4],
    "फ": [2, 3, 5],
    "ब": [1, 2],
    "भ": [4, 5],
    "म": [1, 3, 4],
    "य": [1, 3, 4, 5, 6],
    "र": [1, 2, 3, 5],
    "ल": [1, 2, 3],
    "ळ": [4, 5, 6],
    "व": [1, 2, 3, 6],
    "श": [1, 4, 6],
    "ष": [1, 2, 3, 4, 6],
    "स": [2, 3, 4],
    "ह": [1, 2, 5],
    "ड़": [1, 2, 4, 5, 6],
    "ढ़": [1, 2, 3, 4, 5, 6],
    # Punctuation
    "।": [2, 5, 6],
    "॥": [2, 5, 6],
}

# Bharati Braille — Tamil
TAMIL_DOTS: Dict[str, List[int]] = {
    # Independent vowels
    "அ": [1],
    "ஆ": [3, 4, 5],
    "இ": [2, 4],
    "ஈ": [3, 5],
    "உ": [1, 3, 6],
    "ஊ": [1, 2, 5, 6],
    "எ": [2, 6],
    "ஏ": [1, 5],
    "ஐ": [3, 4],
    "ஒ": [1, 3, 4, 6],
    "ஓ": [1, 3, 5],
    "ஔ": [2, 4, 6],
    # Dependent vowel signs (matras)
    "ா": [3, 4, 5],
    "ி": [2, 4],
    "ீ": [3, 5],
    "ு": [1, 3, 6],
    "ூ": [1, 2, 5, 6],
    "ெ": [2, 6],
    "ே": [1, 5],
    "ை": [3, 4],
    "ொ": [1, 3, 4, 6],
    "ோ": [1, 3, 5],
    "ௌ": [2, 4, 6],
    # Pulli & Aytham
    "்": [4],
    "ஃ": [6],
    # Consonants
    "க": [1, 3],
    "ங": [3, 4, 6],
    "ச": [1, 4],
    "ஞ": [2, 5],
    "ட": [2, 3, 4, 5, 6],
    "ண": [3, 4, 5, 6],
    "த": [2, 3, 4, 5],
    "ந": [1, 3, 4, 5],
    "ன": [5, 6],
    "ப": [1, 2, 3, 4],
    "ம": [1, 3, 4],
    "ய": [1, 3, 4, 5, 6],
    "ர": [1, 2, 3, 5],
    "ற": [1, 2, 4, 5, 6],
    "ல": [1, 2, 3],
    "ள": [4, 5, 6],
    "ழ": [1, 2, 3, 5, 6],
    "வ": [1, 2, 3, 6],
    # Grantha consonants commonly used in Tamil
    "ஜ": [2, 4, 5],
    "ஷ": [1, 2, 3, 4, 6],
    "ஸ": [2, 3, 4],
    "ஹ": [1, 2, 5],
    "ஶ": [1, 4, 6],
}

DIGIT_TO_LETTER: Dict[str, str] = {
    "1": "a",
    "2": "b",
    "3": "c",
    "4": "d",
    "5": "e",
    "6": "f",
    "7": "g",
    "8": "h",
    "9": "i",
    "0": "j",
    # Devanagari digits
    "१": "a",
    "२": "b",
    "३": "c",
    "४": "d",
    "५": "e",
    "६": "f",
    "७": "g",
    "८": "h",
    "९": "i",
    "०": "j",
}

PUNCTUATION_DOTS: Dict[str, List[int]] = {
    ".": [2, 5, 6],
    ",": [2],
    ";": [2, 3],
    ":": [2, 5],
    "!": [2, 3, 5],
    "?": [2, 3, 6],
    "-": [3, 6],
    "–": [3, 6],
    "—": [3, 6],
    "'": [3],
    "’": [3],
    '"': [2, 3, 5, 6],
    "(": [2, 3, 5, 6],
    ")": [2, 3, 5, 6],
    "/": [3, 4],
    "&": [1, 2, 3, 4, 6],
    "+": [2, 3, 5],
    "=": [2, 3, 5, 6],
    "*": [3, 5],
    " ": [],
}

NUMBER_DOTS = [3, 4, 5, 6]

CAPITAL_DOTS_BY_LANG: Dict[str, List[int]] = {
    "en": [6],
    "fr": [4, 6],
    "es": [4, 6],
    "de": [4, 6],
    "hi": [6],
    "ta": [6],
}


def dots_to_unicode(dots: List[int]) -> str:
    """Convert a list of active dot numbers (1-6) to its Unicode Braille character."""
    mask = 0
    for d in dots:
        if 1 <= d <= 6:
            mask |= 1 << (d - 1)
    return chr(0x2800 + mask)


def _get_lang_extra_table(lang: str) -> Dict[str, List[int]]:
    if lang == "fr":
        return FRENCH_EXTRA_DOTS
    if lang == "es":
        return SPANISH_EXTRA_DOTS
    if lang == "de":
        return GERMAN_EXTRA_DOTS
    if lang == "hi":
        return HINDI_DOTS
    if lang == "ta":
        return TAMIL_DOTS
    return {}


def word_to_braille(word: str, lang: str = "en") -> Dict[str, Any]:
    """Convert a single word into Unicode Braille and structured 6-dot tactile cells."""
    lang_code = (lang or "en").strip().lower()
    extra_table = _get_lang_extra_table(lang_code)
    cap_dots = CAPITAL_DOTS_BY_LANG.get(lang_code, [6])

    cells: List[Dict[str, Any]] = []
    in_number_mode = False

    # Case handling applies only to Latin-script languages
    is_latin_lang = lang_code in {"en", "fr", "es", "de"}
    latin_alpha = [c for c in word if c.isalpha() and c.lower() != c.upper()]
    is_all_caps_word = (
        is_latin_lang and len(latin_alpha) >= 2 and all(c.isupper() for c in latin_alpha)
    )
    all_caps_emitted = False

    for ch in word:
        # Digits (ASCII or Devanagari)
        if ch in DIGIT_TO_LETTER:
            if not in_number_mode:
                cells.append(
                    {
                        "char": "#",
                        "label": "NUM",
                        "unicode": dots_to_unicode(NUMBER_DOTS),
                        "dots": list(NUMBER_DOTS),
                        "isIndicator": True,
                    }
                )
                in_number_mode = True
            dots = LATIN_LETTER_DOTS[DIGIT_TO_LETTER[ch]]
            cells.append(
                {
                    "char": ch,
                    "label": ch,
                    "unicode": dots_to_unicode(dots),
                    "dots": list(dots),
                    "isIndicator": False,
                }
            )
            continue

        in_number_mode = False

        # Direct match in script/language-specific table (Hindi, Tamil, or punctuation like ¿ ¡)
        if ch in extra_table:
            dots = extra_table[ch]
            cells.append(
                {
                    "char": ch,
                    "label": ch,
                    "unicode": dots_to_unicode(dots),
                    "dots": list(dots),
                    "isIndicator": ch in {"्", "்"},
                }
            )
            continue

        # Lowercase lookup in language-specific Latin accents OR base Latin letters
        lower = ch.lower()
        dots_lookup = extra_table.get(lower) or LATIN_LETTER_DOTS.get(lower)
        if dots_lookup is not None:
            has_case = ch.lower() != ch.upper()
            if is_latin_lang and has_case:
                if is_all_caps_word:
                    if not all_caps_emitted:
                        for _ in range(2):
                            cells.append(
                                {
                                    "char": "CAP",
                                    "label": "CAPS",
                                    "unicode": dots_to_unicode(cap_dots),
                                    "dots": list(cap_dots),
                                    "isIndicator": True,
                                }
                            )
                        all_caps_emitted = True
                elif ch.isupper():
                    cells.append(
                        {
                            "char": "CAP",
                            "label": "CAP",
                            "unicode": dots_to_unicode(cap_dots),
                            "dots": list(cap_dots),
                            "isIndicator": True,
                        }
                    )
            cells.append(
                {
                    "char": ch,
                    "label": ch,
                    "unicode": dots_to_unicode(dots_lookup),
                    "dots": list(dots_lookup),
                    "isIndicator": False,
                }
            )
            continue

        # Shared punctuation
        if ch in PUNCTUATION_DOTS:
            dots = PUNCTUATION_DOTS[ch]
            cells.append(
                {
                    "char": ch,
                    "label": "SPC" if ch == " " else ch,
                    "unicode": dots_to_unicode(dots),
                    "dots": list(dots),
                    "isIndicator": False,
                }
            )

    unicode_str = "".join(cell["unicode"] for cell in cells)
    return {
        "word": word,
        "unicode": unicode_str,
        "cells": cells,
    }
