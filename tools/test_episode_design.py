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
            self.assertEqual(design.read(folder / "cast.json"), {})
            (folder / "cast.json").write_text(
                json.dumps(design.make_cast(folder, ["welder"]))
            )

    def test_cast(self):
        for folder in (self.a, self.b):
            design.check_cast(folder)
        actors = design.read(self.a / "cast.json")
        actors["welder"]["top"] = "#000000"
        (self.b / "cast.json").write_text(json.dumps(actors))
        with self.assertRaisesRegex(ValueError, "Repeated character"):
            design.check_cast(self.b)

    def test_script_roles(self):
        from plan_episode import ROOT, process

        episode = design.read(ROOT / "docs/examples/episode.json")
        for roles in (
            [],
            ["owl"],
            ["owl", "engineer", "星"],
            [f"crew-{n}" for n in range(10)],
        ):
            episode["lead_roles"] = roles
            (self.a / "episode.json").write_text(json.dumps(episode))
            process(self.a, True, True)
            actors = design.read(self.a / "cast.json")
            self.assertEqual(list(actors), roles)
            design.check_cast(self.a)
            if "owl" in roles:
                actors["owl"] = {"design": "nightOwl"}
                (self.a / "cast.json").write_text(json.dumps(actors))
                process(self.a)
                self.assertEqual(design.make_cast(self.a, roles)["owl"], actors["owl"])

    def test_no_required_character(self):
        from plan_episode import ROOT, compile_plan

        episode = design.read(ROOT / "docs/examples/episode.json")
        del episode["lead_roles"], episode["cast"]
        self.assertEqual(compile_plan(episode)["story.json"]["lead_roles"], [])
        episode.update(cast="Birds", lead_roles=["owl", "owl"])
        with self.assertRaises(ValueError):
            compile_plan(episode)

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
