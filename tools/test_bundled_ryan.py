"""Exercise timed Ryan synthesis and FFmpeg without starting the neural network."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import qwen_ryan
import soundfile as sf
from series_style import lock, validate

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qwen3-tts"))
import ryan


class BundledRyan(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ffmpeg"), "Needs FFmpeg for studio mastering")
    def test_timed_passages(self):
        def synthetic_audio(takes, path, device, model):
            self.assertEqual(takes[0]["pause_ms"], 0)
            t = np.arange(24000) / 24000
            sf.write(path, 0.1 * np.sin(2 * np.pi * 440 * t), 24000)

        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            work = project / "out" / "ryan"
            work.mkdir(parents=True)
            (project / "audio").mkdir()
            for src in (ROOT / "docs/examples/ryan").glob("*.json"):
                shutil.copy(src, project)
            lines = json.loads((project / "narration.json").read_text())
            duration = json.loads((project / "story.json").read_text())["duration"]
            args = SimpleNamespace(bundled=True, only=None)
            with (
                patch.object(ryan, "restore"),
                patch.object(ryan, "load_model") as load,
                patch.object(ryan, "render", side_effect=synthetic_audio) as render,
            ):
                qwen_ryan.synth(args, project, work, lines, duration)
                load.assert_called_once()
                self.assertEqual(render.call_count, len(lines))
                # Cached phrases remain usable without loading the model again.
                qwen_ryan.synth(args, project, work, lines, duration)
                load.assert_called_once()
                self.assertEqual(render.call_count, len(lines))
            qwen_ryan.master(project, work, lines, duration)
            wav = lock(project)
            self.assertEqual(sf.info(wav).frames, duration * 48000)
            receipt = validate(project, wav)
            self.assertEqual(
                [p["tone"] for p in receipt["passages"]],
                ["hook", "suspense", "reveal", "payoff"],
            )
            receipt["model_sha256"] = "wrong"
            wav.with_suffix(".json").write_text(json.dumps(receipt))
            with self.assertRaises(ValueError):
                validate(project, wav)
