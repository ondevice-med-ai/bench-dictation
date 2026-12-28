"""Baseline: Whisper small, run by faster-whisper with 8-bit weights and its standard settings.

1. Download the weights once. Run from the root of the repository:

    uvx hf download Systran/faster-whisper-small --revision 536b0662742c02347bc0e980a01041f333bce120 \
        --local-dir .local/models/faster-whisper-small

2. Run it. Use dictation-en-dev-v1 for development and dictation-en-public-v1 for a run to publish:

    uv run --with faster-whisper==1.2.1 --with ctranslate2==4.9.5 \
        bench run faster-whisper-small/r1 --suite dictation-en-dev-v1 \
        --device <device> --handle <handle> --environment <environment.json> \
        --artifact model=.local/models/faster-whisper-small/model.bin \
        --artifact config=.local/models/faster-whisper-small/config.json \
        --artifact tokenizer=.local/models/faster-whisper-small/tokenizer.json \
        --artifact vocabulary=.local/models/faster-whisper-small/vocabulary.txt

It runs on the CPU. Set the environment variable DICTATION_DEVICE=cuda to use an NVIDIA graphics card.
"""

import os
import wave
from importlib.metadata import version
from pathlib import Path


def load(parameters, artifacts, seed):
    from faster_whisper import WhisperModel

    for package in parameters["packages"]:
        name, wanted = package.split("==")
        if version(name) != wanted:
            raise RuntimeError(f"{name} {version(name)} is installed, this candidate needs {wanted}")
    folders = {Path(file).parent for file in artifacts.values()}
    if len(folders) != 1:
        raise RuntimeError("Keep the four files in one folder")
    model = WhisperModel(
        str(folders.pop()),
        device=os.environ.get("DICTATION_DEVICE", "cpu"),
        compute_type=parameters["compute_type"],
        cpu_threads=parameters["cpu_threads"],
        local_files_only=True,
    )
    return model, parameters


def samples(path):
    """Read a 16 kHz mono 16-bit WAV file as numbers between -1 and 1."""
    import numpy as np

    with wave.open(path) as audio:
        return np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2").astype("float32") / 32768


def predict(case, state):
    model, parameters = state
    audio = samples(case["assets"][0])
    segments, _ = model.transcribe(audio, language=case["language"], beam_size=parameters["beam_size"])
    text = "".join(segment.text for segment in segments).strip()
    return {"text": text} if text else None
