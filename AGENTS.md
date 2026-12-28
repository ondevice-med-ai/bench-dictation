# Agent instructions

Read [TASK.md](TASK.md) first. The [shared instructions](https://github.com/ondevice-med-ai/methodology/blob/v0.2.0/AGENTS.md) also apply. This benchmark is **active**: it accepts models, runs, studies and cases.

| The person wants to | Do this | You may add only |
|---|---|---|
| Compare their model with the baseline | [Add a model](#add-a-model) | `candidates/<name>/r<N>/`, `submissions/` |
| Run a published model on their computer | [Repeat a run](#repeat-a-run) | `submissions/<name>/<run>/` |
| Contribute recordings or use a public dataset | [Add data](#add-data) | `proposals/` or `studies/` |
| Explore a question | [Write a study](#write-a-study) | `studies/<date>-<slug>/` |

One row of the table per pull request. Do not edit any existing file, including the dataset, `scorer/`, `suites/`, `schemas/`, `pyproject.toml`, `uv.lock` and the leaderboard: the check refuses the pull request. If one of them seems wrong, open an issue.

## Add a model

**1. Ask the person** what you cannot find out yourself:

- where the weights can be downloaded, at a fixed revision, and their licence;
- which public package or repository runs the model, and which model it derives from;
- their GitHub login, a short device name such as `rtx4050-laptop`, and whether to use the processor or the graphics card.

If the weights or the code cannot be public, stop and say so: nobody could repeat the result. They can still write a study. Ask before large downloads.

**2. Set up** on a new branch:

```sh
git switch -c add-<name>
uv sync
uv run bench new-candidate <name>
```

**3. Fill in `candidates/<name>/r1/`.** Use [`faster-whisper-small`](candidates/faster-whisper-small/r1/) as the model to follow.

- `candidate.yaml`: change `input_mode` from `text` to `audio`. Set `author` to the GitHub login. List every file of the weights under `artifacts` with its URL, revision, SHA-256 and licence. Put the settings under `parameters`, with the exact versions of the packages in `packages`.
- `adapter.py`: `load` prepares the model once; `predict` receives one recording and returns `{"text": ...}` or `None`. At the top, write the commands to install and run it, and the model it derives from.
- Do not add packages to `pyproject.toml`. Install them for one command with `uv run --with <package>==<version>`.
- Only these two files are allowed in the folder. Longer code belongs in a public package or repository, at a fixed version.

**4. Try it** on the development suite. These runs stay in `.local/`, which Git ignores.

```sh
uv run --with <package>==<version> bench run <name>/r1 --suite dictation-en-dev-v1 \
    --device <device> --handle <handle> --operator <github-login> \
    --environment .local/environment.json --artifact <role>=<file>
```

Repeat `--artifact` for each file. Leave out `--operator` if the handle is the GitHub login. `.local/environment.json` says what really ran the model:

```json
{
  "accelerators": [{"model": "NVIDIA GeForce RTX 4050 Laptop GPU", "vram_gib": 6, "driver": "581.15"}],
  "runtime": {"engine": "faster-whisper", "version": "1.2.1", "backend": "CUDA int8", "threads": 4},
  "settings": {"power": "plugged-in"}
}
```

Use `"accelerators": []` when only the processor works. Read `predictions.jsonl` in the folder the command prints. If every case failed, the errors are on the terminal.

Tune only on this suite. Do not read the public references in `datasets/` or the public transcripts in `submissions/` to improve the model.

**5. Publish two runs on the same computer,** with nothing else running: the new model and the baseline. Commands for the baseline are at the top of [its adapter](candidates/faster-whisper-small/r1/adapter.py). Use the same processor or graphics card for both, otherwise the times cannot be compared.

Commit the candidate first, then use the command of step 4 with `--suite dictation-en-public-v1`. The runs appear in `submissions/`. Keep them as they are, even if the baseline wins.

**6. Check and open the pull request:**

```sh
git add candidates submissions
git commit -m "Add <name>"
uv run bench validate --changed
uv run bench leaderboard --preview
```

Fill in the template. Report both results, the device, every failed attempt and the limits. Do not commit the leaderboard: the maintainer rebuilds it.

To change a published model, run `uv run bench new-candidate <name> --revise`. It creates `r2`; `r1` never changes.

## Repeat a run

```sh
uv run --with <package>==<version> bench reproduce <name>/<run> \
    --device <device> --handle <handle> --operator <github-login> \
    --environment .local/environment.json --artifact <role>=<file>
```

Read the adapter before running it. Then follow step 6.

## Add data

A published dataset never changes. New material is collected for `dictation-en/v2`, and the maintainer builds it.

- **A few recordings:** `uv run bench new-case <slug> --dataset dictation-en/v2`, one per recording. Put the WAV file (16 kHz, mono, 16 bit, at most 2 MB) in the same folder. In `case.json`, replace `input` with `assets` (path and SHA-256) and give the reference as in [the dataset](datasets/dictation-en/v1/README.md#format). Say in `synthetic_origin` which voice or tool made it, and its licence.
- **Many recordings:** write a study with the script that generates them, the texts and a few examples. Do not commit the whole set.
- **A public dataset:** write a study with its link, version, licence and a script that downloads it into `.local/`. Do not commit its audio. Results on it stay in the study and do not enter the leaderboard.

Texts must be invented. A person may read them aloud only if they agree in writing to publish their voice. Never use recordings of real visits or patients, even anonymised or already public.

### Record the same texts with another accent

[`transcripts.md`](datasets/dictation-en/v1/transcripts.md) is the script to read. Using the same texts shows what the accent alone changes.

1. Each speaker agrees in writing to publish their voice under CC BY 4.0. Keep the signed form private: never commit it.
2. Read each text as it is written, with its hesitations and corrections. Stay silent where it says `[3 s]`. Use the speaker's usual pronunciation of the medicines.
3. Save WAV files, 16 kHz, mono, 16 bit, named `<id>-<accent>-<speaker number>.wav`, such as `public-07-nigerian-01.wav`. Do not use names of people.
4. Write a study with the accent, the device, the number of speakers and up to three example files. Say where the maintainer can get the rest.

A synthetic voice with that accent works too: name the tool and its licence. A dictation stays in the split of its ID, `dev` or `public`, whoever reads it.

[AfriSpeech-200](https://huggingface.co/datasets/intronhealth/afrispeech-200) already has real African voices reading clinical English. Its licence (CC BY-NC-SA 4.0) does not allow copying it here, but a study can measure models on it.

## Write a study

`uv run bench new-study <slug>` creates the README to fill in. A study may contain scripts and small result files. Follow step 6 to check it.

## For maintainers

- Changes to the scorer, the schema or a dataset need a new suite: copy it under a new ID and run `uv run bench freeze-suite <id>`.
- After merging a run, rebuild the leaderboard with `uv run bench leaderboard`.
- Before pushing: `uv run ruff check .`, `uv run bench validate`, `uv run pytest`.
