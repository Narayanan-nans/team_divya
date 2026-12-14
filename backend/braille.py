"""Grade-1 English Braille converter with 6-dot tactile cell representation."""

from typing import Any, Dict, List

LETTER_DOTS: Dict[str, List[int]] = {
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
}

PUNCTUATION_DOTS: Dict[str, List[int]] = {
    ".": [2, 5, 6],
    ",": [2],
    ";": [2, 3],
    ":": [2, 5],
    "!": [2, 3, 5],
    "?": [2, 3, 6],
    "-": [3, 6],
    "'": [3],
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

CAPITAL_DOTS = [6]
NUMBER_DOTS = [3, 4, 5, 6]


def dots_to_unicode(dots: List[int]) -> str:
    """Convert a list of active dot numbers (1-6) to its Unicode Braille character."""
    mask = 0
    for d in dots:
        if 1 <= d <= 6:
            mask |= 1 << (d - 1)
    return chr(0x2800 + mask)


def word_to_braille(word: str) -> Dict[str, Any]:
    """Convert a single word into Unicode Braille and structured 6-dot tactile cells."""
    cells: List[Dict[str, Any]] = []
    in_number_mode = False

    alpha_chars = [c for c in word if c.isalpha()]
    is_all_caps_word = len(alpha_chars) >= 2 and all(c.isupper() for c in alpha_chars)
    all_caps_emitted = False

    for ch in word:
        if ch.isdigit():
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
            dots = LETTER_DOTS[DIGIT_TO_LETTER[ch]]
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

        if ch.isalpha():
            lower = ch.lower()
            if lower in LETTER_DOTS:
                if is_all_caps_word:
                    if not all_caps_emitted:
                        for _ in range(2):
                            cells.append(
                                {
                                    "char": "CAP",
                                    "label": "CAPS",
                                    "unicode": dots_to_unicode(CAPITAL_DOTS),
                                    "dots": list(CAPITAL_DOTS),
                                    "isIndicator": True,
                                }
                            )
                        all_caps_emitted = True
                elif ch.isupper():
                    cells.append(
                        {
                            "char": "CAP",
                            "label": "CAP",
                            "unicode": dots_to_unicode(CAPITAL_DOTS),
                            "dots": list(CAPITAL_DOTS),
                            "isIndicator": True,
                        }
                    )
                dots = LETTER_DOTS[lower]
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
