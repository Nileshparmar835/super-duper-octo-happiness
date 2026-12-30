"""Compare each lead pose with the stored studio drawing, excluding text."""
from pathlib import Path
import sys
from PIL import Image, ImageChops, ImageStat

def check(current, master):
    with Image.open(current) as a, Image.open(master) as b:
        if a.size != (1440,1056) or a.size != b.size:
            raise SystemExit('Unexpected pose sheet size')
        diff = ImageChops.difference(a.convert('RGB'), b.convert('RGB'))
    failed = []
    for row, role in enumerate(('owner','rival')):
        for i in range(6):
            x, y = 12+i*238, 528*row+56
            tile = diff.crop((x,y,x+226,y+418))
            error = sum(ImageStat.Stat(tile).mean)/3
            print(f'{role} {i+1}  mean channel difference {error:.3f}')
            if error > 1.25:
                failed.append(f'{role} {i+1}')
    if failed:
        raise SystemExit('Review changed poses before rendering. '+', '.join(failed))
    print('All 12 poses match the studio baseline within tolerance.')

if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(__file__).resolve().parents[1]/'characters'/'park-poses.png')
