import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import episode_design as design


class EpisodeDesign(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a, self.b = [Path(tmp.name) / name for name in ("auction", "turbine")]
        for folder in (self.a, self.b):
            folder.mkdir()
            for name in ("poses.html", "compare.html"):
                (folder / name).write_text("")
            design.initialize(folder)

    def test_cast(self):
        for folder in (self.a, self.b):
            design.check_cast(folder)
        actors = design.read(self.a / "cast.json")
        actors["owner"]["top"] = "#000000"
        (self.b / "cast.json").write_text(json.dumps(actors))
        with self.assertRaisesRegex(ValueError, "Repeated character"):
            design.check_cast(self.b)

    def test_set(self):
        with self.assertRaises(ValueError):
            design.check_world(self.a)
        source = "export default function build(){box(0x123456,0,1,2)}"
        (self.a / "technical.js").write_text(source)
        design.check_world(self.a)
        (self.b / "technical.js").write_text(
            "// new\n" + source.replace("123456", "fedcba")
        )
        with self.assertRaises(ValueError):
            design.check_world(self.b)

    def test_static_meshes(self):
        group = {"p": [0, 1, 2], "items": [[1] * 16 + [0, 1, 0]]}
        key = design.set_fingerprint([group])
        design.register_sets(self.a, {key})
        group["items"][0][-1] = 1
        with self.assertRaisesRegex(ValueError, "Repeated background"):
            design.register_sets(
                self.b, {design.set_fingerprint([group, {"cast": True}])}
            )
        group["items"][0][12] = 20
        design.register_sets(self.b, {design.set_fingerprint([group])})
