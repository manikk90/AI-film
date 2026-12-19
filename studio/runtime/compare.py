"""Compare a matched pair of five-second 24 fps lighting tests. Requires FFmpeg, NumPy and Pillow."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def decode(src, *args):
    return subprocess.check_output(['ffmpeg', '-v', 'error', '-i', src, *args, '-'])


def compare(a, b, folder):
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=False)
    audio = [decode(src, '-map', '0:a:0', '-f', 's16le') for src in (a, b)]
    if audio[0] != audio[1] or not any(audio[0]):
        raise ValueError('Expected identical non-silent PCM')
    frames = []
    for src in (a, b):
        info = json.loads(subprocess.check_output([
            'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
            'stream=width,height,avg_frame_rate', '-of', 'json', src]))['streams'][0]
        if info != dict(width=1288, height=540, avg_frame_rate='24/1'):
            raise ValueError(info)
        raw = decode(src, '-map', '0:v:0', '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24')
        f = np.frombuffer(raw, np.uint8).reshape(120, 540, 1288, 3)
        frames.append(f)
        gray = np.asarray(Image.fromarray(f[60, :150]).convert('L'))
        print('Upper bright area %', round(float((gray > 190).mean() * 100), 3))
        print('Minimum frame change', min(float(np.abs(x.astype(np.int16) - y).mean())
                                          for x, y in zip(f, f[1:])))
    for i in (0, 30, 60, 90, 119):
        Image.fromarray(np.vstack([f[i] for f in frames])).resize((644, 540)).save(out / f'pair{i}.jpg')
    print('Matching PCM bytes', len(audio[0]))


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('compare.py A.mp4 B.mp4 NEW_OUTPUT_DIR')
    compare(*sys.argv[1:])
