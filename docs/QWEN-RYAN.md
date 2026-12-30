# Qwen3-TTS Ryan edition

**[Let the script decide the cast and world](../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

**[Automatic Ryan delivery and complete video workflow](RYAN-DIRECTION.md)** · Use this for new series episodes. Leave tone unset for automatic expression, review the directions against the script and keep the approved Ryan voice, episode-specific cast and visual style through final export.

**[Use the included Qwen3 Ryan model](BUNDLED-RYAN.md)** · For new episodes with the full 1.7B weights, set `RYAN_BUNDLED=1` before setup and narration. Keep that setting in new terminals. With it unset, the original Q5_K workflow remains available.

The approved default English mix uses the existing 63-second picture and the original clean score and effects stems. The archived M5 recording remains available. New M5 synthesis requires [external setup](../M5.md). The narration WAV and corresponding JSON timing report are in projects/coaster/audio. No cloud API or voice cloning is required.

## Default for all future videos

Run SETUP.bat on Windows or bash setup.sh on Linux. On x64 Windows and Linux, doctor and first synthesis install the pinned speech.cpp runtime and Q5_K weights (about 1.57 GB) into the ignored .ryan directory. Internet is required initially. For a local installation set RYAN_MODEL to the GGUF file and RYAN_SPEECH to the runtime executable. Keep the .gguf.json sidecar beside the weights. No automatic fallback to another voice.

Use the studio commands in an activated environment. Replace SLUG with your episode name.

```bash
python studio.py narrate SLUG
python studio.py lock-voice SLUG
python studio.py proof SLUG
python studio.py render SLUG
```

Before locking, open out/voice-review.html to compare the new take with the approved Ryan recording. Locking copies the reviewed take and receipt to audio/Qwen3-Ryan.wav and audio/Qwen3-Ryan.json. Keep both files in Git. Final rendering checks the locked WAV, narration, timing and directions. See [legacy M5 notes](../M5.md) for older projects.

Use natural American English with a warm, confident, energetic science-storytelling delivery. Open with curiosity, build suspense, slow slightly for the explanation and land the twist with a smile. Keep the speaker fixed. Refer to projects/coaster/ryan.json for phrasing examples. Write new directions for new passages. Rate in narration.json is a legacy M5 control. For Ryan use the direction field for pacing and a new seed for a different take.

## Expressive delivery

Listen to the [15-second Ryan sample](examples/ryan/Ryan-Expressive.mp3). Keep one recognizable speaker. Use contractions and spoken phrasing. Give a key word room to land. Avoid exaggerated changes between adjacent passages, artificial laughter, forced breaths and a constant trailer voice.

For automatic expression omit tone. For an override at the start of a phrase in episode.json, set `"tone": "suspense"` or one of the other values below. Use `"new_phrase": true` when starting a new thought after the first shot. Keep one thought across visual cuts. For example, a quiet question can span two camera moves before a separate reveal.

| Tone | Intended delivery |
|---|---|
| hook | Genuine curiosity and a gentle lift on the key word |
| story | Warm, connected conversation |
| test | A direct invitation to watch what changes |
| suspense | Quieter anticipation with room for a reaction |
| reveal | A small burst of surprise, then relax |
| explain | Clear groups of words with focus on the mechanism |
| payoff | A slight smile and a settled ending |

Without a tone, the generator uses the beat at the start of the passage, then falls back to sentence order and wording. A numbered ryan.json entry can override tone and direction. The direction field goes only to the model. An existing custom direction without a tone keeps its original mix settings. Use the audition page to check the result. Timing and gain cues are subtle and the recorded performance varies by take. If the voice sounds rushed, rewrite the line or change its window. Lock only the take you want to reuse.

## Reuse the mastered performance

With the normal studio setup, run the following from the repository root.

```powershell
.\COASTER.bat voice coaster --voice projects/coaster/audio/Qwen3-Ryan.wav
```

The output is a timestamped MP4 in projects/coaster/out. The voice command discards old audio and stream-copies the picture. Use this command only with a matching script and timing.

## Generate new takes

1. Install the studio environment and [speech.cpp](https://github.com/nyosegawa/speech.cpp/releases/tag/v0.20.3). Put the speech executable on PATH or pass --speech with its path. The tested runtime was the Linux x64 CPU release.
2. From the [model conversion](https://huggingface.co/sakasegawa/Qwen3-TTS-12Hz-1.7B-CustomVoice-GGUF/tree/a72e6c6575d67652488cdffc1c863215a9899978) download Qwen3-TTS-12Hz-1.7B-CustomVoice-Q5_K.gguf and its matching .gguf.json sidecar into a local folder outside the repository. Preserve their names. The tool verifies the GGUF checksum. These are Apache 2.0 weights converted from [Qwen3-TTS CustomVoice](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice). Keep the model outside Git.
3. Use an activated studio Python environment. Supply the exact model path. Change coaster to a new slug for a different episode. Keep the approved coaster WAV intact when experimenting.

```powershell
$model = "C:\Models\Qwen3-TTS-12Hz-1.7B-CustomVoice-Q5_K.gguf"
python tools/qwen_ryan.py coaster --model $model --generate-only
python tools/qwen_ryan.py coaster --model $model
```

The pipeline reads narration.json in timeline order. ryan.json has optional English directions and seeds keyed by passage number starting at one. The tool removes M5 delivery tags before speaking. The optional delivery field in a passage permits punctuation changes while preserving the words. Set expressive instructions separately from spoken words. Keep the same voice across all passages.

Review the generated WAVs in out/ryan. Change the direction or seed and rerun with --only 2 3 to regenerate those passages. Run again without --only to master all takes. The script reuses matching cached performances, trims excess quiet, preserves consonants, limits tempo changes to 0.90–1.15 and applies 40 ms fades. Rewrite or retake passages that overrun. Update the captions and picture for any script changes. Review the mono WAV and the final mix separately. Validate delivery with python tools/check_release.py coaster PATH_TO_MP4.

Manual generation writes a candidate under out. Run studio.py audition SLUG and studio.py lock-voice SLUG before the default proof and render.
