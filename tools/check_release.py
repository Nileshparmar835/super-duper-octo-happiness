"""Decode a completed short and verify the delivery format against its timeline."""
import argparse
import json
from pathlib import Path
import re
import subprocess
from fractions import Fraction

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('project')
parser.add_argument('file',type=Path)
args=parser.parse_args()
if not re.fullmatch('[a-z0-9][a-z0-9_-]*',args.project):
    parser.error('Invalid project name')
root=Path(__file__).resolve().parents[1]
duration=json.loads((root/'projects'/args.project/'story.json').read_text(encoding='utf8'))['duration']
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',args.file]))
streams=meta['streams']
if len(streams)!=2 or {s['codec_type'] for s in streams}!={'audio','video'}:
    raise SystemExit('Expected a picture and one mixed audio stream')
v=next(s for s in streams if s['codec_type']=='video')
a=next(s for s in streams if s['codec_type']=='audio')
if (v['codec_name'],v['width'],v['height'],Fraction(v['avg_frame_rate']),v['pix_fmt'])!=('h264',720,1280,30,'yuv420p'):
    raise SystemExit('Unexpected video format')
if (a['codec_name'],a['sample_rate'])!=('aac','48000'):
    raise SystemExit('Expected 48 kHz AAC')
if int(v['nb_frames'])!=round(duration*30) or any(abs(float(s['duration'])-duration)>.04 for s in streams):
    raise SystemExit('Timeline, video and audio must match')
check=subprocess.run(['ffmpeg','-nostats','-hide_banner','-xerror','-i',args.file,'-af','ebur128=peak=true','-f','null','-'],stderr=subprocess.PIPE,text=True,check=True)
summary=check.stderr.split('Summary:')[-1]
integrated=float(re.search(r'I:\s+([-\d.]+) LUFS',summary)[1])
peak=float(re.search(r'Peak:\s+([-\d.]+) dBFS',summary)[1])
if peak>-.9 or not -21<=integrated<=-13:
    raise SystemExit(f'Review loudness {integrated} LUFS / {peak} dBTP')
print(f"PASS  {v['nb_frames']} frames, {duration}s, {integrated} LUFS, {peak} dBTP")
