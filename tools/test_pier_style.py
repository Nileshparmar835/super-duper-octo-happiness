import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from episode_design import check_painter, initialize, silhouette
from plan_episode import compile_plan, ROOT, scene_light

class StyleTests(unittest.TestCase):
    def test_new_cast_uses_reference(self):
        with TemporaryDirectory() as folder:
            project = Path(folder)
            (project/'compare.html').write_text('')
            initialize(project)
            (project/'cast.json').write_text('{"Sam":{"outfit":"hoodie"}}')
            check_painter(project)
            (project/f'{project.name}_cast.js').write_text('// parkLead(g)\nrick(g,person)')
            with self.assertRaisesRegex(ValueError,'legacy painter'):
                check_painter(project)
            (project/'cast.json').write_text('{}')
            check_painter(project)

    def test_recolor_is_not_a_new_design(self):
        self.assertEqual(silhouette(dict(outfit='hoodie',top='#555555')),
                         silhouette(dict(outfit='hoodie',top='#889944')))
        self.assertNotEqual(silhouette(dict(hairStyle='bun')),silhouette(dict(hairStyle='cap')))

    def test_scene_settings(self):
        plan=json.loads((ROOT/'docs/examples/episode.json').read_text())
        shot=plan['shots'][0]
        location=plan['locations'][shot['location']]
        location.update(time='night', weather='drizzle', effects={'plane':1.25})
        shot['effects']={'reflection':.48}
        plan['effects']={'default':{'saturation':1.04}}
        fx=compile_plan(plan)['story.json']['effects']['scenes'][str(shot['scene'])]
        self.assertTrue(fx['night'] and fx['rain'])
        self.assertEqual((fx['plane'],fx['reflection'],fx['saturation']),(1.25,.48,1.04))
        self.assertFalse(scene_light(location,True)['rain'])
        self.assertFalse(scene_light(dict(time='day',weather='dry, no rain'),False)['reflection'])

if __name__=='__main__':unittest.main()
