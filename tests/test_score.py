import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scorer"))

from normalise import normalise  # noqa: E402
from score import check, score  # noqa: E402

PARTS = [
    {"kind": None, "text": "Continue "},
    {"kind": "med", "text": "metformin"},
    {"kind": None, "text": " "},
    {"kind": "num", "text": "five hundred milligrams"},
    {"kind": None, "text": ". There is "},
    {"kind": "neg", "text": "no chest pain"},
    {"kind": None, "text": " on the "},
    {"kind": "side", "text": "left"},
    {"kind": None, "text": " side."},
]


def result(text, status="ok"):
    output = {"text": text} if status == "ok" else None
    reference = {"status": "ok", "output": {"text": "".join(p["text"] for p in PARTS), "parts": PARTS}}
    case = {"reference": reference, "subsets": ["plain", "clean"]}
    return score([{"case": case, "prediction": {"status": status, "output": output}}])


@pytest.mark.parametrize(
    ("spoken", "written"),
    [
        ("five hundred milligrams", "500mg"),
        ("one hundred and forty two over eighty eight", "142/88"),
        ("eleven point two grams per deciliter", "11.2 g/dL"),
        ("zero point nine", "0.9"),
        ("two point five", "2.50"),
        ("eighty five thousand", "85,000"),
        ("eighty five thousand", "85 thousand"),
        ("ninety three percent", "93%"),
        ("thirty eight point four degrees", "38.4°"),
        ("seventy five micrograms", "75 µg"),
        ("does not take", "doesn't take"),
        ("twenty-four hours", "24 hours"),
        ("chest x-ray", "Chest X ray"),
        ("one hundred and seventy one centimeters", "171 cm"),
        ("the last I N R was", "Ah, the last INR was"),
    ],
)
def test_same_words(spoken, written):
    assert normalise(spoken) == normalise(written)


@pytest.mark.parametrize(
    ("one", "other"), [("fifteen", "fifty"), ("0.5 mg", "5 mg"), ("5 mg", "5 mcg"), ("one hundred", "one thousand")]
)
def test_different_values_stay_different(one, other):
    assert normalise(one) != normalise(other)


def test_numbers_in_a_row_are_not_added():
    assert normalise("two five") == ["2", "5"]
    assert normalise("twenty twenty five") == ["20", "25"]


def test_perfect_transcript_in_another_style():
    metrics = result("continue Metformin 500 mg. there is no chest pain on the left side")
    assert set(metrics.values()) == {0, None}  # None: no recording of that style


@pytest.mark.parametrize(
    ("text", "metric"),
    [
        ("Continue metoprolol 500 mg. There is no chest pain on the left side.", "medication-error-rate"),
        ("Continue metformin 50 mg. There is no chest pain on the left side.", "number-error-rate"),
        ("Continue metformin 500 mcg. There is no chest pain on the left side.", "number-error-rate"),
        ("Continue metformin 500 mg. There is chest pain on the left side.", "negation-error-rate"),
        ("Continue metformin 500 mg. There is no chest pain on the right side.", "side-error-rate"),
    ],
)
def test_one_critical_error(text, metric):
    metrics = result(text)
    assert metrics["critical-error-rate"] == 0.25
    assert metrics[metric] == 1
    assert metrics["word-error-rate"] > 0


@pytest.mark.parametrize("status", ["timeout", "error", "abstain"])
def test_failure_misses_everything(status):
    metrics = result("", status)
    assert metrics["critical-error-rate"] == metrics["word-error-rate"] == 1


CORRECTED = {
    "parts": [
        {"kind": None, "text": "Um, start metoprolol "},
        {"kind": "cut", "text": "fifty, sorry,"},
        {"kind": None, "text": " "},
        {"kind": "num", "text": "twenty five milligrams"},
        {"kind": None, "text": " daily."},
    ]
}


@pytest.mark.parametrize(
    ("text", "errors", "right"),
    [
        ("Um, start metoprolol 50, sorry, 25 mg daily.", 0, True),
        ("Start metoprolol 25 mg daily.", 0, True),
        ("Start metoprolol 50 mg daily.", 1, False),
    ],
)
def test_words_taken_back_may_be_left_out(text, errors, right):
    found, _, items = check(CORRECTED, text)
    assert (found, items[0][1]) == (errors, right)


def test_text_without_speech():
    def control(text):
        return {"case": {"reference": {"status": "abstain"}}, "prediction": {"status": "ok", "output": {"text": text}}}

    assert score([control("Thank you."), control(" ")])["text-without-speech"] == 1


def test_published_references_score_zero():
    manifest = json.loads((ROOT / "datasets/dictation-en/v1/manifest.json").read_text(encoding="utf-8"))
    rows = [
        {"case": case, "prediction": {"status": "ok", "output": {"text": case["reference"]["output"]["text"]}}}
        for case in manifest["cases"]
        if case["reference"]["status"] == "ok"
    ]
    metrics = score(rows)
    assert all(not value for value in metrics.values())
