# dictation-en v1

Invented medical dictations in English, read by synthetic voices. No patient, clinician or real recording is involved. License: CC BY 4.0.

| | Development | Public |
|---|---|---|
| Plain dictations | 6 | 22 |
| Hesitant dictations | 4 | 14 |
| Long dictations | 2 | 8 |
| Recordings with speech, clean and noisy | 24 | 88 |
| Recordings without speech | 2 | 2 |
| Minutes | 6 | 29 |
| Voices | 2 | 6 |

The voices are American and British, and no voice is in both splits. The words of every recording are in [`transcripts.md`](transcripts.md), which is also a script for [recording other accents](../../../AGENTS.md#record-the-same-texts-with-another-accent).

## How it was made

1. The texts in [`texts.yaml`](texts.yaml) were invented for this benchmark. Critical items are marked in them.
2. [`tools/build_dataset.py`](../../../tools/build_dataset.py) read them with [Kokoro 82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache-2.0) through `kokoro-onnx` 0.7.0.
3. The sounds of 37 words, such as prednisone and amlodipine, were wrong or stressed in the wrong place. They were corrected with MedlinePlus and other public sources: see [`pronunciations.yaml`](pronunciations.yaml).
4. The noisy version adds generated room noise and mains hum, 10 dB below the voice.
5. Two controls have no speech: near silence and room noise.

| File | SHA-256 |
|---|---|
| `kokoro-v1.0.onnx` | `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5` |
| `voices-v1.0.bin` | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |

## Why the hesitations look like this

The kinds of hesitation follow real speech. In the public transcripts of [PriMock57](https://github.com/babylonhealth/primock57) (57 mock visits, 51,389 words spoken by doctors) we counted 3.4 "um" or "uh" and 1.2 immediately repeated words every 100 words. Our hesitant dictations have 5.6 "um" or "uh" every 100 words: more than average, to test this difficulty on purpose. No text or audio was copied.

Earlier work on [real medical dictations](https://aclanthology.org/P99-1083/) found that recognisers mistake these sounds for words. The length of the silences, 2 to 5 seconds, is our choice and was not measured.

## Format

`manifest.json` follows the [shared standard](https://github.com/ondevice-med-ai/methodology/blob/v0.2.0/BENCHMARK_STANDARD.md#datasets-and-suites). The reference holds the full text and its parts. `kind` is `med`, `num`, `neg`, `side`, `cut` for words repeated or taken back, or `null` for the text in between; joined together, the parts give the full text.

```json
{"status": "ok", "output": {
  "text": "Continue metformin five hundred milligrams.",
  "parts": [
    {"kind": null, "text": "Continue "},
    {"kind": "med", "text": "metformin"},
    {"kind": null, "text": " "},
    {"kind": "num", "text": "five hundred milligrams"},
    {"kind": null, "text": "."}
  ]
}}
```

A recording without speech has the reference `{"status": "abstain"}`.

## Limits

- No clinician has reviewed the texts yet. The pronunciation of every medicine was checked against published sources, not by a clinician's ear. Some medicines have more than one accepted pronunciation; the dataset uses one.
- Only American and British accents. Other accents, such as African and Indian English, are planned for a later version.
- There is no spoken punctuation, such as "new paragraph", and no slurred or interrupted words.
