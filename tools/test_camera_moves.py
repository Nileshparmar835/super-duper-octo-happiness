import json
import math
import unittest

import numpy as np

from camera_moves import MOVES, move_camera, select
from plan_episode import ROOT, compile_plan


class CameraTests(unittest.TestCase):
    def test_framing(self):
        for mode in MOVES:
            frames = [move_camera([0, 1, 6], [0, 1, 0], 42, u, 2, mode)
                      for u in np.linspace(0, 1, 51)]
            widths = [np.linalg.norm(np.subtract(a,b))*math.tan(math.radians(lens/2))
                      for a,b,lens in frames]
            self.assertTrue(np.isfinite(widths).all())
            if mode == 'establish':
                self.assertGreater(widths[0], widths[-1]*1.1)
            if mode == 'pullback':
                self.assertGreater(widths[-1], widths[0]*1.2)
            if mode == 'orbit':
                self.assertLess(frames[0][0][0]*frames[-1][0][0], 0)
            if mode == 'crane':
                self.assertGreater(frames[-1][0][1], frames[0][0][1])

    def test_optical_alignment(self):
        self.assertEqual(select({}, 1, True), 'exact')
        self.assertTrue(all(select({}, i) == 'exact' for i in range(32)))
        base = ([2,4,8],[0,1,0],46)
        self.assertEqual(move_camera(*base,.45,2,'exact'),base)

    def test_authored_move(self):
        plan = json.loads((ROOT/'docs/examples/episode.json').read_text())
        plan['shots'][0]['camera_move']='crane'
        shot = compile_plan(plan)['story.json']['shots'][0]
        self.assertEqual(select(shot,0,True), 'crane')
        plan['shots'][0]['camera_move']='typo'
        with self.assertRaises(ValueError):
            compile_plan(plan)
