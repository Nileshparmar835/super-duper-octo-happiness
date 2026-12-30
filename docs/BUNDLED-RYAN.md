# Natural English narration with Qwen3 Ryan

**[Let the script decide the cast and world](../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

**[Automatic Ryan delivery and complete video workflow](RYAN-DIRECTION.md)** · Use this for new series episodes. Leave tone unset for automatic expression, review the directions against the script and keep the approved Ryan voice, episode-specific cast and visual style through final export.

Use [ryan.py](../qwen3-tts/ryan.py) to turn a script into one mono PCM WAV with **Qwen3-TTS CustomVoice 1.7B, English, Ryan**. Each passage gets its own acting direction, timing and seed. The [example](../qwen3-tts/examples/ryan.json) takes Ryan from curiosity to anticipation, surprise and a relaxed finish.

**For Claude**, open this repo and use [CLAUDE.md](../CLAUDE.md) and the [Ryan narration workflow](../.claude/skills/ryan-narration/SKILL.md). Try this request.

> Turn my video outline into a natural English voiceover for Ryan. Open with a question the picture can answer. Sound like you're showing one friend something surprising. Let the audience guess, then land the answer on the reveal. Save the JSON, check it, render the WAV and flag any lines that need a second take.

## Timed videos with the bundled model

This checkout includes the complete Qwen3-TTS 12Hz CustomVoice 1.7B model and tokenizer under [qwen3-tts](../qwen3-tts/). No second repository or hosted TTS key is needed. The standalone and embedded tokenizer weights are identical. The runner uses only the embedded copy. Use the included [performance](examples/ryan/Ryan-Expressive.mp3) to judge delivery. This was recorded with the earlier Q5_K runtime. The full model can sound different even with the same speaker and seed.

For a video, use the studio setup below from the repository root with Python 3.12, FFmpeg and ffprobe on PATH. Use a full checkout. Setup requires internet for Python packages and Chromium. Leave **RYAN_BUNDLED=1** set in each new terminal for setup, doctor and synthesis. This selects the local weights and skips the separate speech.cpp model download.

**Windows PowerShell**

```powershell
$env:RYAN_BUNDLED="1"
.\SETUP.bat
$py = ".\.venv-coaster\Scripts\python.exe"
& $py studio.py narrate SLUG
```

**Linux**

```sh
export RYAN_BUNDLED=1
bash setup.sh
source .venv-coaster/bin/activate
python studio.py narrate SLUG
```

Replace SLUG with an existing episode name. To start a project, use [the studio guide](../CLAUDE.md), create an episode and compile it before narration. Keep the approved coaster recording intact. Use [the timed example](examples/ryan/narration.json) for the studio format and [its matching shots](examples/ryan/story.json) for tone placement. The JSON array of objects in the standalone example below is only for ryan.py.

1. Write contractions, spell out units, and keep one thought together across cuts. Leave tone unset for automatic selection. Override only on a phrase start. Edit episode.json and recompile when that file exists.
2. Run narrate. The studio applies its timing windows, 0.90–1.15 speed limits, pauses, gain and mastering. Retake or shorten any overlong phrase. Never change caption words through a delivery override.
3. Open `projects/SLUG/out/voice-review.html` and listen against the approved performance. Check speech clarity, pauses and timing. After review, run `python studio.py lock-voice SLUG`, then `python studio.py proof SLUG`. Use the same Python executable as above. Review the sheet and motion proof before `python studio.py render SLUG`. Preserve the final WAV and receipt.
4. For the original lower-memory Q5_K workflow, unset RYAN_BUNDLED and follow [the original setup](QWEN-RYAN.md). The cache records which weights produced each take. Existing locked audio stays fixed until replaced deliberately.

## Standalone voice setup

Use this section for a free-running WAV without a film project. Skip the separate environment if you already installed the bundled studio environment. Run all commands from the repository root.


Use Python 3.12 and Git. Budget about 20 GB free for the checkout, rebuilt weights, dependencies and caches. A machine with 16 GB RAM or more is preferable. An 8 GB laptop may run out of memory. In that case, draft and validate the script locally and render on a larger machine.

If you already have this checkout, open its root and skip the clone.

```sh
git clone --depth 1 https://github.com/Nileshparmar835/super-duper-octo-happiness.git
cd super-duper-octo-happiness
```

### Windows PowerShell, CPU

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
& $py -m pip install -r qwen3-tts/requirements-ryan.txt
& $py qwen3-tts/ryan.py --check
& $py qwen3-tts/ryan.py --prepare
& $py qwen3-tts/ryan.py
```

For the commands below, replace `python` with `& .\.venv\Scripts\python.exe` in PowerShell.

### Linux, CPU

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r qwen3-tts/requirements-ryan.txt
python qwen3-tts/ryan.py --check
python qwen3-tts/ryan.py --prepare
python qwen3-tts/ryan.py
```

The example writes **samples/Ryan-expressive.wav**. Use a different output filename for each take to avoid replacing it. The original tts.py still runs its fixed greeting demo.

- `--check` needs only Python. It prints the exact words, directions, seeds and pauses without loading the model.
- `--prepare` joins 77 model parts and 14 embedded speech tokenizer parts, verifies SHA-256 and keeps the originals. Rendering also performs this check. A separate top-level tokenizer rebuild is unnecessary.
- Model loading uses local files. The runner requests Hugging Face offline mode and disables ONNX Runtime telemetry after import. For strict isolation, disconnect networking after setup. No hosted TTS key is needed.

## Direct your own take

```sh
python qwen3-tts/ryan.py --text "Which sign looks bigger?" --tone hook --out samples/hook.wav
python qwen3-tts/ryan.py --script qwen3-tts/examples/ryan.json --out samples/take-one.wav
```

Copy the example to `samples/story.json` and edit it as UTF-8. Use only spoken words in **text**. Keep breaths natural with phrasing and punctuation. Literal tags like `<breath>` can be spoken aloud.

```json
[
  {"tone":"hook","text":"See that tiny wheel under the track?"},
  {"tone":"suspense","text":"Watch it as the car goes over the hill.","pause_ms":320},
  {"tone":"reveal","text":"That's the wheel that keeps the car on the track.","direction":"Warm conversational American English. Give a little extra weight to keeps, then relax.","seed":812}
]
```

```sh
python qwen3-tts/ryan.py --script samples/story.json --check
python qwen3-tts/ryan.py --script samples/story.json --out samples/story.wav
```

| Tone | How Ryan should deliver it | Added pause |
| --- | --- | ---: |
| hook | Ask with genuine curiosity | 200 ms |
| story | Connect ideas with an easy rhythm | 130 ms |
| test | Invite the viewer to try something | 210 ms |
| suspense | Lower the voice a little before the change | 300 ms |
| reveal | Emphasize one surprising detail | 180 ms |
| explain | Slow down for the mechanism | 150 ms |
| payoff | Smile slightly and let the final pitch fall | 220 ms |

Only text is required. Omitting **tone** selects delivery from context. See the complete eleven-mode guide above. A custom **direction** replaces the entire acting prompt and goes to the model separately. **pause_ms** adds 0–3000 ms after the passage, including the last one. Internal pauses vary. The runner trims quiet edges, adds short fades and adjusts peak level across the whole take. It doesn't force sentences into video timestamps.

### Listen and refine

- Play the take against the edit. Listen for rushed explanations, repeated words, odd pronunciations, missing endings and sudden changes in energy. Use contractions and spell out tricky numbers. Keep connected phrases together.
- If a line feels flat, change just that passage's seed or direction. The default seed starts at 4711 and increases by one per passage. Use `--seed 8200` for another full take. Explicit passage seeds take priority. Results vary with hardware and runtime.
- If the reveal lands late, shorten the setup or reduce the preceding pause. Keep the preferred WAV with its JSON. A direction guides the performance and still needs a listening pass.

### Troubleshooting

- Missing parts or checksum failure — check the clone finished. Move a damaged rebuilt file aside and run `--prepare` again. Keep the tracked split files.
- CPU errors with BF16 — on a machine with enough RAM, set `$env:RYAN_FP32="1"` in PowerShell or `export RYAN_FP32=1` on Linux. This uses more memory.
- NVIDIA GPU — use a compatible CUDA build of torch and torchaudio in place of the CPU wheels. The runner selects CUDA when available. Use `--device cpu` to force CPU.
- The FlashAttention warning is expected with PyTorch SDPA. If SoX is missing, install the SoX executable and put it on PATH.
- Run `python -m unittest discover -s qwen3-tts -p test_ryan.py` for script, checksum and simulated audio tests. These checks don't assess speech quality.
