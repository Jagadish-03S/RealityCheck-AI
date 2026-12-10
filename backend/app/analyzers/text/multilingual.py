import re
from typing import Dict


def detect_language_script(text: str) -> Dict[str, str]:
    """
    Detect English, Hindi (Devanagari), or Kannada script.
    Clearly notes when a language is unsupported for automated fact-checking.
    """
    devanagari = len(re.findall(r"[\u0900-\u097F]", text))
    kannada = len(re.findall(r"[\u0C80-\u0CFF]", text))
    latin = len(re.findall(r"[A-Za-z]", text))

    if kannada > devanagari and kannada > latin:
        return {
            "language": "Kannada",
            "code": "kn",
            "note": "Kannada script detected. Original text preserved; automated English-only models may have reduced reliability.",
        }
    if devanagari > kannada and devanagari > latin:
        return {
            "language": "Hindi",
            "code": "hi",
            "note": "Hindi (Devanagari) script detected. Original text preserved; automated English-only models may have reduced reliability.",
        }
    return {
        "language": "English",
        "code": "en",
        "note": "Latin/English script detected.",
    }
