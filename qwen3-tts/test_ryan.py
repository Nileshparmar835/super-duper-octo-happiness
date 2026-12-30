import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import ryan
import soundfile as sf


class TestRyan(unittest.TestCase):
    def test_plan(self):
        rows = json.loads((ryan.ROOT / "examples/ryan.json").read_text())
        lines = list(ryan.plan(rows, 4711))
        self.assertEqual([x["seed"] for x in lines], list(range(4711, 4715)))
        self.assertEqual(len({x["direction"] for x in lines}), 4)
        for invalid in [
            {"seed": -1},
            {"pause_ms": 3001},
            {"tone": "typo"},
            {"direction": " "},
            {"extra": 1},
        ]:
            with self.assertRaises(ValueError):
                list(ryan.plan([dict(text="Hi", **invalid)], 0))

    def test_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            model = root / "customvoice-1.7b"
            manifest = {}
            for path in [model, model / "speech_tokenizer"]:
                path.mkdir()
                for i, data in enumerate([b"a", b"b"]):
                    (path / f"model.safetensors.part-{i:03d}").write_bytes(data)
                manifest[(path / "model.safetensors").relative_to(root).as_posix()] = (
                    hashlib.sha256(b"ab").hexdigest()
                )
            (root / "checksums.json").write_text(json.dumps(manifest))
            with patch.multiple(ryan, ROOT=root, MODEL=model):
                ryan.restore()
                dest = model / "model.safetensors"
                self.assertEqual(dest.read_bytes(), b"ab")
                dest.write_bytes(b"bad")
                with self.assertRaises(ValueError):
                    ryan.restore()
                self.assertEqual(dest.read_bytes(), b"bad")
                dest.unlink()
                (model / "model.safetensors.part-000").unlink()
                with self.assertRaises(ValueError):
                    ryan.restore()
                self.assertFalse(dest.exists())

    @patch.dict(os.environ)
    def test_audio_assembly(self):
        modules = {k: MagicMock() for k in ("torch", "qwen_tts", "onnxruntime")}
        generate = modules[
            "qwen_tts"
        ].Qwen3TTSModel.from_pretrained.return_value.generate_custom_voice
        generate.return_value = ([np.sin(np.arange(2400) * 0.2)], 24000)
        lines = list(
            ryan.plan(
                [
                    {"text": "Listen.", "direction": "Warm", "pause_ms": 100},
                    {"text": "Ready?", "pause_ms": 0},
                ],
                4,
            )
        )
        with tempfile.TemporaryDirectory() as tmp, patch.dict("sys.modules", modules):
            out = Path(tmp) / "test.wav"
            ryan.render(lines, out, "cpu")
            modules["onnxruntime"].disable_telemetry_events.assert_called_once()
            args = generate.call_args_list[0].kwargs
            self.assertEqual(
                (args["text"], args["speaker"], args["language"], args["instruct"]),
                ("Listen.", "Ryan", "English", "Warm"),
            )
            y, sr = sf.read(out)
            self.assertEqual((len(y), sr), (7200, 24000))
            self.assertFalse(y[2400:4800].any())
            self.assertAlmostEqual(abs(y).max(), 0.89, places=3)
