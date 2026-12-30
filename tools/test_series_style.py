import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from series_style import stamp, choose, lock, check_cast, signature
from plan_episode import compile_plan, ROOT


class SeriesTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p=Path(tmp.name)
        (self.p/'out').mkdir()
        (self.p/'audio').mkdir()
        self.wav=self.p/'out/Qwen3-Ryan.wav'
        self.wav.write_bytes(b'test take')
        self.story={'shots':[{'start':0,'text':'Watch this.','scene':0}],'duration':2}
        (self.p/'story.json').write_text(json.dumps(self.story))
        (self.p/'narration.json').write_text('[[0,"Watch this."]]')
        stamp(self.p,self.wav)

    def test_freeze_and_edit(self):
        with self.assertRaises(ValueError):choose(self.p,True)
        fixed=lock(self.p)
        self.wav.write_bytes(b'other take')
        self.assertEqual(choose(self.p,True).read_bytes(),b'test take')
        self.assertEqual(choose(self.p),fixed)
        fixed.write_bytes(b'edited')
        with self.assertRaises(ValueError):choose(self.p)

    def test_stale_input(self):
        lock(self.p)
        (self.p/'narration.json').write_text('[[0,"Watch this.",1,123]]')
        with self.assertRaises(ValueError):choose(self.p)
        (self.p/'narration.json').write_text('[[0,"Old script."]]')
        with self.assertRaises(ValueError):signature(self.p)

    def test_cast(self):
        def export(role,width):
            group={'cast':{'role':role},'frames':[1,2,3,4],'items':[[width,0,0,0,0,2,0]]}
            with gzip.open(self.p/'out/0.gz','wt') as f:json.dump({'groups':[group]},f)
        export('guest',1)
        with self.assertRaises(ValueError):check_cast(self.p)
        export('owner',2)
        with self.assertRaises(ValueError):check_cast(self.p)
        export('owner',1)
        check_cast(self.p)

    def test_plan_options(self):
        src=json.loads((ROOT/'docs/examples/episode.json').read_text())
        src['shots'][0].update(rate=.99,seed=35)
        data=compile_plan(src)
        self.assertEqual(data['narration.json'][0][2:],[.99,35])
        self.assertEqual(data['story.json']['lead_roles'],['owner'])
        src['shots'][0]['rate']=1.3
        with self.assertRaises(ValueError):compile_plan(src)

    def test_reference(self):
        project=ROOT/'projects/coaster'
        self.assertEqual(choose(project,True).name,'Qwen3-Ryan.wav')
        self.assertEqual(choose(project,True,narrator='M5').name,'M5-master.wav')

    def test_directions_and_no_fallback(self):
        lock(self.p)
        self.assertEqual(choose(self.p),choose(self.p,True))
        self.assertIsNone(choose(self.p,narrator='M5'))
        (self.p/'ryan.json').write_text('{"1":{"seed":55}}')
        with self.assertRaises(ValueError):choose(self.p)


if __name__=='__main__':
    unittest.main()
