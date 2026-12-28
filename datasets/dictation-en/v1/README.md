# dictation-en v1

Invented medical dictations in English, read by synthetic voices. No patient, clinician or real recording is involved. License: CC BY 4.0.

| | Development | Public |
|---|---|---|
| Dictations | 6 | 22 |
| Recordings with speech, clean and noisy | 12 | 44 |
| Recordings without speech | 2 | 2 |
| Voices | 2 | 6 |

The voices are American and British, and no voice is in both splits. The public recordings last 7.4 minutes in total, from 5 to 34 seconds each.

## How it was made

1. The texts in [`texts.yaml`](texts.yaml) were invented for this benchmark. Critical items are marked in them.
2. [`tools/build_dataset.py`](../../../tools/build_dataset.py) read them with [Kokoro 82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache-2.0) through `kokoro-onnx` 0.7.0.
3. The sounds of 24 words, such as prednisone and amlodipine, were wrong or stressed in the wrong place. They were corrected with MedlinePlus and other public sources: see [`pronunciations.yaml`](pronunciations.yaml).
4. The noisy version adds generated room noise and mains hum, 10 dB below the voice.
5. Two controls have no speech: near silence and room noise.

| File | SHA-256 |
|---|---|
| `kokoro-v1.0.onnx` | `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5` |
| `voices-v1.0.bin` | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |

## Format

`manifest.json` follows the [shared standard](https://github.com/ondevice-med-ai/methodology/blob/v0.2.0/BENCHMARK_STANDARD.md#datasets-and-suites). The reference holds the full text and its parts. `kind` is `med`, `num`, `neg`, `side`, or `null` for the text in between; joined together, the parts give the full text.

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
- The speech has no hesitations, corrections or spoken punctuation.

As a check, a larger model ([Whisper large-v3 turbo](https://huggingface.co/deepdml/faster-whisper-large-v3-turbo-ct2), 8-bit) transcribed the 28 clean dictations. It got 4 of the 31 medicines wrong, against 11 for the baseline.
