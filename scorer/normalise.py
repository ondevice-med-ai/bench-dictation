"""Turns English text into comparable words, so that "five hundred milligrams" and "500 mg" are the same."""

import re
import unicodedata

UNITS = {
    word: number
    for number, word in enumerate(
        "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen".split()
    )
}
TENS = {
    word: number * 10
    for number, word in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)
}
SAME = {
    "milligram": "mg", "milligrams": "mg", "milligramme": "mg", "milligrammes": "mg", "mgs": "mg",
    "microgram": "mcg", "micrograms": "mcg", "ug": "mcg", "μg": "mcg",
    "gram": "g", "grams": "g", "gm": "g", "kilogram": "kg", "kilograms": "kg", "kilo": "kg", "kilos": "kg", "kgs": "kg",
    "milliliter": "ml", "milliliters": "ml", "millilitre": "ml", "millilitres": "ml",
    "centimeter": "cm", "centimeters": "cm", "centimetre": "cm", "centimetres": "cm",
    "millimeter": "mm", "millimeters": "mm", "millimetre": "mm", "millimetres": "mm",
    "deciliter": "dl", "decilitre": "dl", "liter": "l", "litre": "l", "liters": "l", "litres": "l",
    "haemoglobin": "hemoglobin", "diarrhoea": "diarrhea", "oedema": "edema", "anaemia": "anemia",
}
# Hesitations do not count, whether they are written or left out.
HESITATIONS = {"um", "umm", "uhm", "uh", "uhh", "ah", "erm", "hmm", "mhm"}
PHRASES = [
    (r"\bi[ .]*n[ .]*r\b", " inr "),
    (r"\bbpm\b", " beats per minute "),
    (r"\bcannot\b|\bcan't\b", " can not "),
    (r"\bwon't\b", " will not "),
    (r"n't\b", " not "),
    (r"'s\b", "s"),
    (r"(?<=\d),(?=\d{3}\b)", ""),
    (r"(?<=\d)\s*/\s*(?=\d)", " over "),
    (r"(?<=[a-zμ])\s*/\s*(?=[a-z])", " per "),
    (r"%", " percent "),
    (r"°\s*[cf]?\b|°", " degrees "),
    (r"(?<=\d)(?=[a-zμ])", " "),
]


def numbers(words: list[str]) -> list[str]:
    """Replace spelled-out numbers with digits."""
    result, i = [], 0
    while i < len(words):
        if words[i] not in UNITS and words[i] not in TENS:
            # "85 thousand" is 85000
            if words[i] == "thousand" and result and result[-1].isdigit():
                result[-1] = str(int(result[-1]) * 1000)
            else:
                result.append(words[i])
            i += 1
            continue
        total = group = 0
        last = None  # what the previous word was, to know which word may follow
        while i < len(words):
            word = words[i]
            following = words[i + 1] if i + 1 < len(words) else ""
            if word in UNITS and (
                last in (None, "hundred", "thousand") or last == "ten" and 0 < UNITS[word] < 10
            ):
                group, last = group + UNITS[word], "unit"
            elif word in TENS and last in (None, "hundred", "thousand"):
                group, last = group + TENS[word], "ten"
            elif word == "hundred" and last == "unit" and 0 < group < 10:
                group, last = group * 100, "hundred"
            elif word == "thousand" and last in ("unit", "ten", "hundred") and total == 0:
                total, group, last = group * 1000, 0, "thousand"
            elif word == "and" and last in ("hundred", "thousand") and (following in UNITS or following in TENS):
                pass
            else:
                break
            i += 1
        text = str(total + group)
        if i + 1 < len(words) and words[i] == "point" and words[i + 1] in UNITS and UNITS[words[i + 1]] < 10:
            i += 1
            text += "."
            while i < len(words) and words[i] in UNITS and UNITS[words[i]] < 10:
                text += str(UNITS[words[i]])
                i += 1
        result.append(text)
    return result


def normalise(text: str) -> list[str]:
    text = unicodedata.normalize("NFKC", text).lower().replace("’", "'")
    for pattern, replacement in PHRASES:
        text = re.sub(pattern, replacement, text)
    words = re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+", text)
    # 7.50 and 7.5 are the same value
    words = [word.rstrip("0").rstrip(".") if "." in word else word for word in words]
    return numbers([SAME.get(word, word) for word in words if word not in HESITATIONS])
