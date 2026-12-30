"""Render an uncaptioned close look at light and motion in four selected shots."""
from render import drawset,W,H,out
from timeline import shots,starts
import subprocess

with subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','bgr24',
    '-video_size',f'{W}x{H}','-framerate','30','-i','-','-an','-c:v','libx264',
    '-crf','16','-preset','veryfast','-threads','3','-pix_fmt','yuv420p','-movflags','+faststart',
    str(out/'lighting-reel.mp4')],stdin=subprocess.PIPE) as encoder:
    for i in [5,8,13,22]:
        draw,resources=drawset(shots[i]['scene'])
        frames=round(starts[i+1]*30)-round(starts[i]*30)
        for j in range(frames):
            encoder.stdin.write(draw(j/(frames+8)).tobytes())
        for r in resources:r.release()
        print(i,flush=True)
    encoder.stdin.close()
    if encoder.wait():raise RuntimeError('Encoding failed')
