"""Run from an episode directory after export. Sample actual cameras and lighting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from render import cv2, np, drawset, out, shots

def board():
    rows=[]
    for index,shot in enumerate(shots):
        draw,resources=drawset(shot['scene'])
        try:
            views=[draw(t) for t in (.04,.5,.96)]
            if any(not np.isfinite(x).all() or x.std()<2 for x in views):
                raise RuntimeError(f'Check blank or broken camera in shot {index+1}')
            row=np.hstack(views)
            label=np.full((34,row.shape[1],3),29,np.uint8)
            cv2.putText(label,f"{index+1:02}    {shot['start']:.2f}s    {shot.get('camera_move','authored')}",
                        (10,23),cv2.FONT_HERSHEY_SIMPLEX,.56,(244,239,222),1,cv2.LINE_AA)
            rows.extend([label,row])
        finally:
            for resource in resources: resource.release()
    if not cv2.imwrite(str(out/'camera-board.jpg'),np.vstack(rows)):
        raise IOError('Failed to save camera board')
if __name__=='__main__':board()
