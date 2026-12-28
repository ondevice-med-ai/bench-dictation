"""Scorer. It receives the cases with their references and the predictions of the quality repeat.

A critical item is correct only if all its words are transcribed in place, with nothing inserted between them.
Words that the speaker repeats or takes back (kind "cut") may be kept or left out: the version closer to the
transcript is used. A failed or empty prediction misses every word and every critical item. The rules are in TASK.md.
"""

import importlib.util
import itertools
from pathlib import Path

_spec = importlib.util.spec_from_file_location("dictation_normalise", Path(__file__).with_name("normalise.py"))
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
normalise = _module.normalise

STYLES = ["plain", "hesitant", "long", "noisy"]
KINDS = {"medication": "med", "number": "num", "negation": "neg", "side": "side"}


def align(reference: list[str], heard: list[str]) -> tuple[int, list[int | None]]:
    """Edit distance, and for each reference word the position of the identical word heard, or None."""
    n, m = len(reference), len(heard)
    cost = [[i + j if not i or not j else 0 for j in range(m + 1)] for i in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost[i][j] = min(
                cost[i - 1][j - 1] + (reference[i - 1] != heard[j - 1]), cost[i - 1][j] + 1, cost[i][j - 1] + 1
            )
    matched: list[int | None] = [None] * n
    i, j = n, m
    while i and j:
        same = reference[i - 1] == heard[j - 1]
        if cost[i][j] == cost[i - 1][j - 1] + (not same):
            i, j = i - 1, j - 1
            matched[i] = j if same else None
        elif cost[i][j] == cost[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return cost[n][m], matched


def compare(parts: list[dict], heard: list[str]) -> tuple[int, int, list[tuple[dict, bool]]]:
    """Word errors, reference words, and whether each critical item is correct."""
    words, spans = [], []
    for part in parts:
        start = len(words)
        words += normalise(part["text"])
        if part["kind"] in KINDS.values():
            spans.append((part, start, len(words)))
    errors, matched = align(words, heard)
    items = []
    for part, start, end in spans:
        found = matched[start:end]
        items.append((part, None not in found and found[-1] - found[0] == end - start - 1))
    return errors, len(words), items


def check(reference: dict, text: str) -> tuple[int, int, list[tuple[dict, bool]]]:
    """Compare with every version of the reference, with and without each "cut", and keep the closest."""
    parts, heard = reference["parts"], normalise(text)
    cuts = [i for i, part in enumerate(parts) if part["kind"] == "cut"]
    versions = []
    for removed in itertools.product((False, True), repeat=len(cuts)):
        left_out = {i for i, remove in zip(cuts, removed, strict=True) if remove}
        versions.append(compare([part for i, part in enumerate(parts) if i not in left_out], heard))
    return min(versions, key=lambda version: (version[0], sum(not right for _, right in version[2])))


def rate(wrong: int, total: int) -> float | None:
    return round(wrong / total, 6) if total else None


def score(rows: list[dict]) -> dict:
    errors = words = invented = 0
    items = []
    for row in rows:
        reference, prediction = row["case"]["reference"], row["prediction"]
        text = prediction["output"]["text"] if prediction["status"] == "ok" else ""
        if reference["status"] == "abstain":
            invented += bool(text.strip())
            continue
        case_errors, case_words, case_items = check(reference["output"], text)
        errors, words = errors + case_errors, words + case_words
        items += [(part, right, row["case"]["subsets"]) for part, right in case_items]
    metrics = {"critical-error-rate": rate(sum(not right for _, right, _ in items), len(items))}
    for name, kind in KINDS.items():
        mine = [right for part, right, _ in items if part["kind"] == kind]
        metrics[f"{name}-error-rate"] = rate(mine.count(False), len(mine))
    for style in STYLES:
        mine = [right for _, right, subsets in items if style in subsets]
        metrics[f"critical-error-rate-{style}"] = rate(mine.count(False), len(mine))
    metrics["word-error-rate"] = rate(errors, words)
    metrics["text-without-speech"] = invented
    return metrics
