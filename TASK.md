# Task: write down a dictation

Write the words that one person dictates. Do not summarise, correct, complete or rephrase them.

## Input

One WAV file, 16 kHz, mono, 16 bit, and its language. The adapter receives the path in `case["assets"][0]` and the language code in `case["language"]`. The whole recording is available at once.

## Output

```json
{"text": "Continue metformin 500 mg twice daily."}
```

Return `None` when nobody speaks. Empty text counts the same.

The transcript must come from the audio alone, on one computer and without network access. A list of medical words is allowed if it is declared in `candidate.yaml` and was not made from the texts of this dataset.

## What is measured

| Metric | Meaning |
|---|---|
| `critical-error-rate` | **Main measure.** Share of critical items that are wrong or missing |
| `medication-`, `number-`, `negation-`, `side-error-rate` | The same, for each kind of critical item |
| `word-error-rate` | Words substituted, left out or added, over the words dictated |
| `text-without-speech` | Recordings without speech for which the model wrote something |

Critical items are marked in the reference: medicines, numbers with their unit, negations such as "no chest pain", and left or right. An item is correct only if all its words are in the right place. One wrong letter in a medicine is an error. A failed case misses all its words and items.

Writing style does not count. Before comparing, the scorer ignores capitals and punctuation and treats "five hundred milligrams" and "500 mg" as the same. The rules are in [`scorer/normalise.py`](scorer/normalise.py).

**Time** is measured from the complete recording to the complete text, with the model already loaded. Compare it only between runs on the same device, processor or graphics card, and settings.

## Limits of these results

- The voices are synthetic, clear and few. Real dictation is harder, so expect more errors in practice.
- Only American and British accents are included. The pronunciation of medicines was [corrected with public sources](datasets/dictation-en/v1/pronunciations.yaml), but no clinician has checked it by ear.
- The references are public, so results are retrospective, not blind.
- The set is small: do not read much into small differences.

## Open questions

Each can be a [study](AGENTS.md#write-a-study).

1. **Accents and real voices:** how much is lost with African, Indian and other accents, and with real people reading invented texts?
2. **Languages:** Italian, French and Spanish need their own texts and number rules. Which models handle all of them?
3. **Live text:** how should we measure a model that writes while the person is still speaking?
4. **Clean-up:** some tools remove hesitations and rewrite sentences. How do we check that the meaning does not change?
5. **Templates:** can a clinician dictate each field of a report, or dictate freely and have the text sorted into fields?
