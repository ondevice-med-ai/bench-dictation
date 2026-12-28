# Task: write down a dictation

Write the words that one person dictates. Do not summarise, correct, complete or rephrase them.

People hesitate, repeat themselves and change their mind while they dictate. You may leave out hesitations ("um"), repeated words and words that the speaker takes back. For "Start metoprolol fifty, sorry, twenty five milligrams", both "Start metoprolol 50, sorry, 25 mg" and "Start metoprolol 25 mg" are right. "Start metoprolol 50 mg" is wrong.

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
| `critical-error-rate-plain`, `-hesitant`, `-long`, `-noisy` | The same, for each kind of recording |
| `word-error-rate` | Words substituted, left out or added, over the words dictated |
| `text-without-speech` | Recordings without speech for which the model wrote something |

Critical items are marked in the reference: medicines, numbers with their unit, negations such as "no chest pain", and left or right. An item is correct only if all its words are in the right place. One wrong letter in a medicine is an error. A failed case misses all its words and items.

Writing style does not count. Before comparing, the scorer ignores capitals and punctuation and treats "five hundred milligrams" and "500 mg" as the same. The rules are in [`scorer/normalise.py`](scorer/normalise.py).

## Kinds of recording

| Kind | What it tests |
|---|---|
| Plain | Fluent dictations, 5 to 34 seconds |
| Hesitant | "Um", repeated words, corrections and silences up to 5 seconds, 8 to 14 seconds in total |
| Long | Nearly a whole visit note, about one minute |
| Noisy | Every dictation again, with background noise |
| No speech | Silence and noise, where nothing should be written |

Do not compare one kind with another: long dictations contain more numbers and plain ones more medicines, which are harder. Compare models within the same kind.

## Time

Time is measured from the complete recording to the complete text, with the model already loaded. Compare it only between runs on the same device, processor or graphics card, and settings.

## Limits of these results

- The voices are synthetic, clear and few. Their hesitations are written into the text, so they sound tidier than real ones. Expect more errors in practice.
- Only American and British accents are included. The pronunciation of medicines was [corrected with public sources](datasets/dictation-en/v1/pronunciations.yaml), but no clinician has checked it by ear.
- The references are public, so results are retrospective, not blind.
- The set is small: do not read much into small differences.

## Open questions

Each can be a [study](AGENTS.md#write-a-study).

1. **Accents and real voices:** how much is lost with African, Indian and other accents, and with real people reading invented texts?
2. **Languages:** Italian, French and Spanish need their own texts and number rules. Which models handle all of them?
3. **Live text:** how should we measure a model that writes while the person is still speaking?
4. **Rewriting:** some tools also rephrase what was said. How do we check that the meaning does not change?
5. **Templates:** can a clinician dictate each field of a report, or dictate freely and have the text sorted into fields?
