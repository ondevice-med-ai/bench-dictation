"""Maintainers: build dictation-en/v1 from texts.yaml with a synthetic voice.

The voices are not byte-identical across systems, so the published audio, not this script, is the dataset.
Run it from the root of the repository, with the two files of Kokoro (Apache-2.0) in .local/kokoro/:

    uv run --with kokoro-onnx==0.7.0 --with soundfile==0.14.0 python tools/build_dataset.py
"""

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile
import yaml
from kokoro_onnx import Kokoro

ROOT = Path(__file__).parents[1]
FOLDER = ROOT / "datasets/dictation-en/v1"
MODEL = ROOT / ".local/kokoro"
RATE = 16000
# American and British voices. No voice is in both splits.
VOICES = {
    "dev": ["af_sarah", "bm_lewis"],
    "public": ["af_heart", "bm_george", "am_michael", "bf_emma", "am_fenrir", "af_bella"],
}
NOISE_SNR_DB = 10


def parts(marked: str) -> list[dict]:
    """Split "{med:metformin} daily" into its critical items and the text between them."""
    found = []
    for kind, item, plain in re.findall(r"\{(\w+):([^}]+)\}|([^{]+)", marked):
        found.append({"kind": kind or None, "text": item or plain})
    return found


def phonemes(voice: Kokoro, text: str, accent: str, corrections: dict) -> str:
    """The sounds to read, with the words of pronunciations.yaml corrected."""
    language = f"en-{accent}"
    sounds = voice.tokenizer.phonemize(text, language)
    for word, correction in corrections.items():
        if not re.search(rf"\b{word}\b", text, re.IGNORECASE):
            continue
        wrong = voice.tokenizer.phonemize(word, language)
        if accent not in correction or wrong not in sounds:
            sys.exit(f"{word}: no {accent} correction, or its sounds were not found in: {sounds}")
        sounds = sounds.replace(wrong, correction[accent])
    return sounds


def room_noise(samples: int, random: np.random.Generator) -> np.ndarray:
    """Noise with more energy at low frequencies, like a ventilated room, plus mains hum. Level 1."""
    spectrum = np.fft.rfft(random.standard_normal(samples))
    frequencies = np.fft.rfftfreq(samples, 1 / RATE)
    noise = np.fft.irfft(spectrum / np.sqrt(np.maximum(frequencies, 50)), samples)
    noise /= noise.std()
    noise += 0.3 * np.sin(2 * np.pi * 50 * np.arange(samples) / RATE)
    return noise / noise.std()


def resample(audio: np.ndarray, rate: int) -> np.ndarray:
    """Band-limited resampling to 16 kHz in the frequency domain."""
    samples = round(len(audio) * RATE / rate)
    return np.fft.irfft(np.fft.rfft(audio)[: samples // 2 + 1], samples) * samples / len(audio)


def main() -> None:
    if (FOLDER / "manifest.json").exists():
        sys.exit("dictation-en/v1 is already built. A published version never changes: make a new version.")
    voice = Kokoro(str(MODEL / "kokoro-v1.0.onnx"), str(MODEL / "voices-v1.0.bin"))
    random = np.random.default_rng(42)
    (FOLDER / "audio").mkdir(exist_ok=True)
    cases = []

    def add(name: str, group: str, split: str, audio: np.ndarray, subset: str, control: str | None, output) -> None:
        path = FOLDER / "audio" / f"{name}.wav"
        soundfile.write(path, np.clip(audio, -1, 1), RATE, subtype="PCM_16")
        cases.append({
            "id": name, "group": group, "split": split, "language": "en", "input_mode": "audio",
            "subsets": [subset], "control": control,
            "assets": [{"path": f"audio/{name}.wav", "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}],
            "reference": {"status": "ok", "output": output} if output else {"status": "abstain"},
        })

    texts = yaml.safe_load((FOLDER / "texts.yaml").read_text(encoding="utf-8"))
    corrections = yaml.safe_load((FOLDER / "pronunciations.yaml").read_text(encoding="utf-8"))
    for split in ("dev", "public"):
        for number, marked in enumerate(texts[split], 1):
            pieces = parts(marked)
            text = "".join(piece["text"] for piece in pieces)
            speaker = VOICES[split][(number - 1) % len(VOICES[split])]
            sounds = phonemes(voice, text, "gb" if speaker[0] == "b" else "us", corrections)
            speech, rate = voice.create(sounds, voice=speaker, is_phonemes=True)
            speech = np.concatenate([np.zeros(RATE // 4), resample(speech, rate), np.zeros(RATE // 4)])
            speech *= 0.5 / np.abs(speech).max()
            level = np.sqrt((speech**2).mean()) / 10 ** (NOISE_SNR_DB / 20)
            name = f"{split}-{number:02d}"
            output = {"text": text, "parts": pieces}
            add(f"{name}-clean", name, split, speech, "clean", None, output)
            add(f"{name}-noisy", name, split, speech + level * room_noise(len(speech), random), "noisy", None, output)
        for control, level in (("silence", 0.0005), ("room-noise", 0.03)):
            name = f"{split}-{control}"
            add(name, name, split, level * room_noise(8 * RATE, random), "no-speech", control, None)

    manifest = {"schema_version": 1, "id": "dictation-en", "version": "v1", "license": "CC-BY-4.0", "cases": cases}
    text = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    (FOLDER / "manifest.json").write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(cases)} cases")


if __name__ == "__main__":
    main()
