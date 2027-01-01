# How `projects/crooked-wall` and `projects/tide-island` were made

## Pipeline
1. Script, then Ryan takes (Qwen3-TTS 1.7B CustomVoice, CPU) with a written direction per line (`gen_script.py`, `gen_ryan.py`, `takes.py`, `retake.py`).
2. Silence tightening and mild tempo fit (`fit_voice.py`), mastering with `tools/qwen_ryan.py`, voice lock with `studio.py lock-voice`.
3. Word times by PocketSphinx forced alignment (`align.py`); shots are cut on words (`timing.py`).
4. New cast drawn in Chromium with the kit linework (`*_cast.js`, `cast.py`).
5. Sets in Python (`world.py`, `art.py`), renderer in moderngl (`engine.py`), one function per shot (`film.py`), captions with the spoken word in gold (`captions.py`).
6. Preview sheet, 360p proof, motion QA, approval, then final render (`main.py`, `sheet.py`).

These episodes use their own renderer, so `studio.py sheet/verify` do not apply to them.

## The three sound repositories
| Repo | Use |
|---|---|
| [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) (MIT) | Installed locally; `earshot make "description"` rendered the effects and ambience in each `sfx/` folder. |
| [Clipwing/skills](https://github.com/Clipwing/skills) (Real SFX) | Its recorded-sound workflow needs your own library, which was not available. Only three CC0 `uisfx` interface cues bundled with it are used, in the island episode. |
| [WordPress/openverse](https://github.com/WordPress/openverse) | **Not used.** Its API and audio hosts were unreachable from the build sandbox. |

Music is original and synthesized in `sound.py`.

## Rebuild
From the episode folder: copy `audio/Qwen3-Ryan.wav` to `out/`, run `python sound.py` (island: `python sound_earshot.py`), `python main.py sheet`, then `python main.py proof` or `final` until it prints DONE, and mux with ffmpeg.
For the island, `main.py final` renders 1080p; the released file is a 720p copy.

## Release contents
Each `release/` folder holds the preview sheet and a 720p MP4; the crooked wall also has one full-size still per shot in `release/frames/`.
