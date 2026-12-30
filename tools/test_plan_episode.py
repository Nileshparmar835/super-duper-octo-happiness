"""Run with python tools/test_plan_episode.py from the repository root."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from plan_episode import ROOT, compile_plan, process


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.sample = ROOT/'docs/examples/episode.json'
        self.plan = json.loads(self.sample.read_text(encoding='utf-8'))

    def test_timing(self):
        files = compile_plan(self.plan)
        self.assertEqual(files['world.json']['shots'][0]['end'],3.1)
        self.assertEqual(files['world.json']['shots'][1]['end'],8)
        self.assertEqual([t for t,_ in files['narration.json']],[0,3.1])
        self.plan['shots'][1]['new_phrase']=False
        self.assertEqual(len(compile_plan(self.plan)['narration.json']),1)

    def test_invalid_shots(self):
        for key,value in [('location','park'),('start',0.1),('start',9),('scene',0),
                          ('camera',''),('action',''),('sound',''),('captions',['wrong'])]:
            with self.subTest(key=key, value=value):
                plan = json.loads(self.sample.read_text(encoding='utf-8'))
                plan['shots'][1][key] = value
                with self.assertRaises(ValueError):
                    compile_plan(plan)

    def test_explainer(self):
        plan = json.loads((ROOT/'docs/examples/perspective/episode.json').read_text(encoding='utf-8'))
        files = compile_plan(plan)
        self.assertTrue(files['story.json']['explainer'])
        self.assertEqual(files['world.json']['explainer'], plan['explainer'])
        self.assertEqual(files['story.json']['shots'][-1]['beat'], 'payoff')
        del plan['explainer']['evidence']
        with self.assertRaisesRegex(ValueError, 'evidence'):
            compile_plan(plan)

    def test_reveal_needs_test(self):
        plan = json.loads((ROOT/'docs/examples/perspective/episode.json').read_text(encoding='utf-8'))
        for shot in plan['shots']:
            if shot['beat']=='test':
                shot['beat']='close-up'
        with self.assertRaisesRegex(ValueError, 'in order'):
            compile_plan(plan)

    def test_missing_light(self):
        del self.plan['locations']['bench']['light']
        with self.assertRaisesRegex(ValueError,'light'):
            compile_plan(self.plan)

    def test_preserve_edits(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            (folder/'episode.json').write_bytes(self.sample.read_bytes())
            process(folder,write=True)
            process(folder)
            script = folder/'script.txt'
            script.write_text('my edit',encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'stale'):
                process(folder)
            with self.assertRaisesRegex(ValueError,'replace'):
                process(folder,write=True)
            self.assertEqual(script.read_text(encoding='utf-8'),'my edit')


if __name__=='__main__':
    unittest.main()
