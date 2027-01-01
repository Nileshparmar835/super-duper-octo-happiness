"""Run after exporting scenes 0 and 6 from the original coaster sample."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import cv2
import numpy as np
import cinematic
from render import drawset, story


class CinematicTest(unittest.TestCase):
    def test_maps(self):
        day, night = (cinematic.panorama(n) for n in (False, True))
        self.assertGreater(day.max(), 1.)
        self.assertGreater(night.max(), 1.)
        self.assertFalse(np.array_equal(day, night))
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / 'test.hdr')
            self.assertTrue(cv2.imwrite(path, day[...,::-1]))
            np.testing.assert_allclose(cinematic.panorama(False, path), day, atol=.28)

    def test_technical(self):
        fx = cinematic.settings({}, 2, True, True)
        self.assertEqual(fx['particles'], 0)
        self.assertFalse(fx['rain'])
        self.assertEqual(cinematic.settings({'effects':{'scenes':{'2':{'plane':3}}}},2,0,0)['plane'],3)

    def test_effects(self):
        def render(scene, **values):
            with patch.dict(story, effects={'default':values}):
                frame, resources = drawset(scene)
                try:
                    return frame(.5)
                finally:
                    for resource in resources:
                        resource.release()
        for scene, controls in [(0,dict(softness=0, environment=0, saturation=0, particles=0)),
                                (6,dict(volume=0,reflection=0))]:
            base = render(scene)
            for key,value in controls.items():
                with self.subTest(effect=key):
                    delta = cv2.absdiff(base, render(scene, **{key:value}))
                    self.assertGreater(np.count_nonzero(delta), 30)
                    if key=='particles':
                        self.assertLessEqual(np.max(render(scene,particles=0).astype(int)-base),2)


if __name__ == '__main__':
    unittest.main()
