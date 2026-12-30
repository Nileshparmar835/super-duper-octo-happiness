"""Smoke checks for the coaster's material packing, beveled meshes and light passes."""
import unittest
import numpy as np
import cv2
from pathlib import Path
from surfaces import bevel
from render import maps,drawset

class LookTest(unittest.TestCase):
    def test_geometry(self):
        g=bevel()
        points=np.asarray(g['p']).reshape(-1,3)
        normals=np.asarray(g['n']).reshape(-1,3)
        self.assertLess(np.abs(points).max(),.501)
        self.assertGreater(len(points),24)
        self.assertTrue(np.allclose(np.linalg.norm(normals,axis=1),1))
        self.assertTrue((points*np.sign(normals)>=0).all())
        self.assertLess(max(g['idx']),len(points))

    def test_maps(self):
        for texture,channels in zip(maps,[('albedo','roughness'),('normal','metalness')]):
            layers=np.frombuffer(texture.read(),np.uint8).reshape(5,256,256,4)
            for i,name in enumerate(['concrete','asphalt','oxidized-steel','glass','timber']):
                folder=Path('maps')/name
                for key,expected in zip(channels,[layers[i,:,:,:3][:,:,::-1],layers[i,:,:,3]]):
                    self.assertTrue(np.array_equal(cv2.imread(str(folder/(key+'.png')),-1),expected),str(folder/key))

    def test_passes(self):
        for shot in (5,9,13,22):
            draw,buffers=drawset(shot)
            try:
                first=draw(.36)
                self.assertGreater(first.std(),18)
                self.assertGreater(np.mean(cv2.absdiff(first,draw(.54))),1.)
                self.assertLess(np.mean(cv2.absdiff(first,draw(.36))),.1)
            finally:
                for b in buffers:b.release()

if __name__=='__main__':unittest.main()
