"""Write the shader's 256-square packed texture layers as individual PNG maps."""
from render import maps
import cv2
import numpy as np
from pathlib import Path

layers=[np.frombuffer(t.read(),np.uint8).reshape(5,256,256,4) for t in maps]
for i,material in enumerate(['concrete','asphalt','oxidized-steel','glass','timber']):
    target=Path('maps')/material
    target.mkdir(parents=True,exist_ok=True)
    for name,packed in zip(['albedo','normal'],layers):
        if not cv2.imwrite(str(target/(name+'.png')),packed[i,:,:,:3][:,:,::-1]):
            raise OSError(name)
    for name,packed in zip(['roughness','metalness'],layers):
        if not cv2.imwrite(str(target/(name+'.png')),packed[i,:,:,3]):
            raise OSError(name)
