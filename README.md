# Dictation benchmark

**How well can a speech recognition model write down what a clinician dictates, on their own computer, without sending the audio anywhere?**

This repository measures it: synthetic dictations, known answers, one scorer for everyone, and all raw outputs published. It compares methods and is not an app to install. It is part of [OnDevice Med AI](https://github.com/ondevice-med-ai).

| | |
|---|---|
| **The task** | [TASK.md](TASK.md): what goes in, what must come out, what counts as an error |
| **The data** | [dictation-en v1](datasets/dictation-en/v1/README.md): 56 invented dictations in English: fluent, hesitant and long, each clean and with background noise |
| **The results** | [Leaderboard](leaderboard.md) |
| **The baseline** | [`faster-whisper-small`](candidates/faster-whisper-small/r1/adapter.py): Whisper small on an ordinary processor |

Here one person dictates. Transcribing a whole visit, with several people speaking, is a different task and will have its own benchmark.

## Results so far

Only the baseline has been measured, on a laptop processor.

- **Numbers and doses:** 1 error in 340.
- **Medicines: 52 wrong out of 148.** "Atorvastatin" became "a torvastatin".
- **Noise:** 33 critical errors with background noise, 23 without, on the same dictations.
- **No speech:** it wrote "You" when there was only noise.
- **Time:** about 2 seconds for a short dictation and 11 for one of a minute.

So the most useful improvement today is recognising the names of medicines, without losing speed. The voices are synthetic: read the [limits](TASK.md#limits-of-these-results) before quoting a number.

## Add your model

Give this repository to your coding agent and write:

> Read AGENTS.md. Add my speech recognition model to this benchmark and compare it with the baseline on this computer. My model is: …

The agent will need to know where your weights can be downloaded, their licence, and how to run the model from Python. It follows the [step-by-step guide in AGENTS.md](AGENTS.md#add-a-model), which you can also follow by hand.

You do not need to bring data: the recordings are already here. If you have synthetic recordings, or know a public dataset, see [Add data](AGENTS.md#add-data).

**Before you start, check that:**

- anyone can download the weights and any package your model needs, so that others can repeat your result;
- you can publish the adapter, the small file that connects your model to the benchmark, under Apache-2.0;
- the model runs on one computer, with no network. Our goal is a clinician's laptop, so a run on ordinary hardware is the most useful one.

If your model is an existing one made faster, say which one it starts from. The benchmark then shows what your version gains in time and whether it loses anything in accuracy.

## Other ways to help

- **Clinicians:** open an issue to tell us which errors would be dangerous, and which dictations sound unrealistic. You do not need to write code.
- **Lend your accent:** [read the same texts](AGENTS.md#record-the-same-texts-with-another-accent) in your own English. African and Indian accents are the first we need.
- **Run a published model on your computer:** `uv run bench reproduce` shows whether the result holds elsewhere.
- **Found a mistake** in the data or the scoring: open an issue. Published data and results never change; a correction becomes a new version.

## Check that it works

You need [uv](https://docs.astral.sh/uv/) and Git.

```sh
uv sync
uv run bench validate
uv run pytest
```

To run the baseline, follow the commands at the top of [its adapter](candidates/faster-whisper-small/r1/adapter.py). It downloads about 490 MB.

## Where things are

| Path | Content |
|---|---|
| `candidates/` | One folder per model: how to get it and how to run it |
| `submissions/` | One folder per run: raw transcripts and scores |
| `datasets/` | Recordings and reference transcripts |
| `suites/` | What is measured, and with which limits |
| `scorer/` | How transcripts are scored |
| `studies/`, `proposals/` | Research notes and proposed cases, created by the first contribution |

The rules and formats shared by all our benchmarks are in [methodology](https://github.com/ondevice-med-ai/methodology).

---

**Never send patient data or recordings of real visits,** not even anonymised. Code is under [Apache-2.0](LICENSE). Data, results and text are under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Models keep their own licences. This is research on synthetic data, not a medical device and not medical advice.
