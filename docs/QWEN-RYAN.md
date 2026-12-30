# Qwen3-TTS Ryan edition

This alternate English mix uses the existing 63-second picture and the original clean score and effects stems. M5 stays available. The narration WAV and corresponding JSON timing report are in projects/coaster/audio. No cloud API or voice cloning is required.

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

For a new 3D episode pass --voice projects/SLUG/audio/Qwen3-Ryan.wav to both proof and render. Use the same reviewed WAV for each. The M5-specific lock command is unnecessary for this explicit voice selection.
