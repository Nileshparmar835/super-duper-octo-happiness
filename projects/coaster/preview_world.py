"""Generate labelled midpoints using the same 3D renderer and caption timing as the film."""
from movie import caption_index, drawset, labels, caption, blendlabel, shots, starts, out, cv2
from pathlib import Path
import subprocess,sys

for i,shot in enumerate(shots):
    draw,resources=drawset(shot['scene'])
    count=round(starts[i+1]*30)-round(starts[i]*30)
    middle=count//2
    image=draw(middle/(count+8))
    words=labels(i)
    blendlabel(image,caption(words[caption_index(i,middle)]))
    if not cv2.imwrite(str(out/f'f{i:02}.jpg'),image,[cv2.IMWRITE_JPEG_QUALITY,96]):
        raise OSError('Could not write midpoint')
    for r in resources:r.release()
    print(i,flush=True)
subprocess.run([sys.executable,'../../tools/preview_sheet.py',Path.cwd().name,'out/world.jpg','--compare'],check=True)
