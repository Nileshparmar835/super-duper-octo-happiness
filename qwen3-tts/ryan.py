"""Local English narration with Qwen3-TTS CustomVoice and Ryan."""

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "customvoice-1.7b"
TONES = {
    "hook": ("Ask with genuine curiosity. Lift the key word gently.", 200),
    "story": (
        "Tell the story with easy, connected phrasing and a relaxed, lively rhythm.",
        130,
    ),
    "test": ("Invite the listener to watch closely. Stress the action verb.", 210),
    "suspense": ("Lower your voice slightly. Build quiet anticipation.", 300),
    "reveal": (
        "Let a small note of surprise enter your voice. Stress the discovery, then ease back.",
        180,
    ),
    "explain": (
        "Explain it patiently. Group related words and articulate the important detail clearly.",
        150,
    ),
    "payoff": ("Finish with a slight smile and a gentle falling cadence.", 220),
}
BASE = "Warm, conversational American English. Talk to one person. "


def restore():
    """Rebuild only CustomVoice and its embedded codec, preserving all split files."""
    manifest = json.loads((ROOT / "checksums.json").read_text(encoding="utf-8"))
    for folder in (MODEL, MODEL / "speech_tokenizer"):
        dest = folder / "model.safetensors"
        expected = manifest[dest.relative_to(ROOT).as_posix()]
        if dest.is_file():
            with dest.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() == expected:
                    continue
            raise ValueError(
                f"Checksum mismatch in {dest}. Move it aside before rebuilding."
            )
        parts = sorted(folder.glob("model.safetensors.part-*"))
        if not parts or any(
            p.name != f"model.safetensors.part-{i:03d}" for i, p in enumerate(parts)
        ):
            raise ValueError(
                f"Missing or out-of-order parts in {folder}. Finish the Git checkout."
            )
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            staged = Path(tmp) / "model"
            digest = hashlib.sha256()
            with staged.open("wb") as output:
                for part in parts:
                    with part.open("rb") as source:
                        for chunk in iter(lambda: source.read(4 << 20), b""):
                            output.write(chunk)
                            digest.update(chunk)
            if digest.hexdigest() != expected:
                raise ValueError(
                    f"Invalid model parts in {folder}. Check the Git checkout."
                )
            staged.replace(dest)
        print("Verified and rebuilt", dest, flush=True)


def plan(rows, seed):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Provide a nonempty JSON array of passages.")
    for i, row in enumerate(rows):
        if not isinstance(row, dict) or set(row) - {
            "text",
            "tone",
            "direction",
            "seed",
            "pause_ms",
        }:
            raise ValueError(f"Check fields in passage {i + 1}")
        text = row.get("text")
        tone = row.get("tone", "story")
        if (
            not isinstance(text, str)
            or not text.strip()
            or not isinstance(tone, str)
            or tone not in TONES
        ):
            raise ValueError(f"Check text and tone in passage {i + 1}")
        intent, gap = TONES[tone]
        direction = row.get("direction", BASE + intent)
        gap = row.get("pause_ms", gap)
        take = row.get("seed", seed + i)
        if type(gap) is not int or not 0 <= gap <= 3000:
            raise ValueError(f"pause_ms must be 0–3000 in passage {i + 1}")
        if type(take) is not int or not 0 <= take < 2**32:
            raise ValueError(f"Invalid seed in passage {i + 1}")
        if not isinstance(direction, str) or not direction.strip():
            raise ValueError(f"Empty direction in passage {i + 1}")
        yield {
            "text": text.strip(),
            "tone": tone,
            "direction": direction,
            "pause_ms": gap,
            "seed": take,
        }


def load_model(device):
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    import onnxruntime
    import torch

    onnxruntime.disable_telemetry_events()
    from qwen_tts import Qwen3TTSModel

    if device == "auto":
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        torch.set_num_threads(min(6, os.cpu_count() or 1))
        dtype = torch.float32 if os.getenv("RYAN_FP32") == "1" else torch.bfloat16
    else:
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    print("Loading Ryan", device, dtype, flush=True)
    model = Qwen3TTSModel.from_pretrained(
        str(MODEL),
        device_map=device,
        dtype=dtype,
        attn_implementation="sdpa",
        local_files_only=True,
    )
    return model


def render(lines, output, device, model=None):
    if model is None:
        model = load_model(device)
    import numpy as np
    import soundfile as sf
    import torch

    clips = []
    for i, line in enumerate(lines, 1):
        torch.manual_seed(line["seed"])
        with torch.inference_mode():
            wavs, sr = model.generate_custom_voice(
                text=line["text"],
                language="English",
                speaker="Ryan",
                instruct=line["direction"],
                temperature=0.75,
                max_new_tokens=min(1200, max(100, len(line["text"].split()) * 14 + 45)),
            )
        y = np.asarray(wavs[0], dtype=np.float32).reshape(-1)
        if not y.size or not np.isfinite(y).all() or np.max(np.abs(y)) < 0.001:
            raise ValueError(f"Bad audio at passage {i}. Try another seed or CPU FP32.")
        # Keep breaths and consonants. Only shorten quiet padding at the outer edges.
        active = np.flatnonzero(np.abs(y) > np.max(np.abs(y)) * 0.006)
        guard = round(sr * 0.055)
        y = y[max(0, active[0] - guard) : active[-1] + guard + 1].copy()
        n = min(len(y) // 2, round(0.008 * sr))
        if n:
            fade = np.linspace(0, 1, n)
            y[:n] *= fade
            y[-n:] *= fade[::-1]
        clips.extend(
            [y, np.zeros(round(sr * line["pause_ms"] / 1000), dtype=np.float32)]
        )
        print(f"{i} {line['tone']} {len(y) / sr:.2f}s", flush=True)
    full = np.concatenate(clips)
    full *= min(3.0, 0.89 / np.max(np.abs(full)))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        staged = Path(tmp) / "voice.wav"
        sf.write(staged, full, sr, subtype="PCM_16")
        staged.replace(output)
    print("Saved", output)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group()
    source.add_argument("--text")
    source.add_argument("--script", type=Path)
    p.add_argument("--tone", choices=TONES, default="story")
    p.add_argument("--seed", type=int, default=4711)
    p.add_argument("--out", type=Path, default=Path("samples/Ryan-expressive.wav"))
    p.add_argument("--device", choices=["auto", "cpu", "cuda:0"], default="auto")
    p.add_argument(
        "--check",
        action="store_true",
        help="Validate and print directions without loading weights",
    )
    p.add_argument(
        "--prepare", action="store_true", help="Verify or rebuild local weights only"
    )
    args = p.parse_args()
    if args.out.suffix.lower() != ".wav":
        p.error("Use a .wav output path.")
    if args.text is not None:
        rows = [{"text": args.text, "tone": args.tone}]
    else:
        rows = json.loads(
            (args.script or ROOT / "examples/ryan.json").read_text(encoding="utf-8-sig")
        )
    lines = list(plan(rows, args.seed))
    if args.check:
        print(json.dumps(lines, indent=2))
        return
    restore()
    if not args.prepare:
        render(lines, args.out, args.device)


if __name__ == "__main__":
    main()
