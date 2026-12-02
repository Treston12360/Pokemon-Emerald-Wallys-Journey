#!/usr/bin/env python3
"""Video of trainer pictures breathing in the game (Project Prism P5, Brennan 2026-12-02 question 2: "If not show me a
video of the trainer pictures breathing and I will give the yes/no").

Usage: breathe_video.py OUT.mp4 "TITLE|SHOTS_DIR" ...

SHOTS_DIR: a run of tools/prism/tests/t_br_<name>.txt with WJPC_PRISM_TRAINER_BREATHE=1 (64 window shots, one every 3
game frames = 20 a second at real speed: two breaths). For each trainer the video shows the whole window at real
speed, then the trainer's corner (x 960-1920, y 0-780) twice as big at real speed and at half speed. 1920x1080,
H.264 CRF 18, 20 frames a second.
"""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
BOX = (960, 0, 1920, 780)


def label(im, text):
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=F)
    d.rectangle((12, 10, 36 + w, 64), fill=(0, 0, 0))
    d.text((24, 14), text, font=F, fill=(255, 255, 255))
    return im


tmp = tempfile.mkdtemp(prefix='breathe')
k = 0
for item in sys.argv[2:]:
    title, shots = item.split('|')
    names = sorted(glob.glob(os.path.join(shots, 'br*.png')))
    if not names:
        sys.exit('no shots in ' + shots)
    frames = [Image.open(n).convert('RGB') for n in names]
    seq = [(f, '%s - breathing (real speed)' % title, False) for f in frames]
    seq += [(f, '%s - close-up 2x (real speed)' % title, True) for f in frames]
    seq += [(f, '%s - close-up 2x (half speed)' % title, True) for f in frames for _ in (0, 1)]
    for f, text, close in seq:
        if close:
            c = f.crop(BOX)
            big = c.resize((c.width * 2, c.height * 2), Image.NEAREST)
            canvas = Image.new('RGB', (1920, 1080), (0, 0, 0))
            # the trainer's part of the 2x crop: 1920 wide from the middle, from the top
            canvas.paste(big.crop(((big.width - 1920) // 2 if big.width > 1920 else 0, 0,
                                   (big.width - 1920) // 2 + 1920 if big.width > 1920 else big.width, 1080)), (0, 0))
            img = canvas
        else:
            img = f.copy()
        label(img, text).save(os.path.join(tmp, 'f%05d.png' % k))
        k += 1
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '20', '-i', os.path.join(tmp, 'f%05d.png'),
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], check=True)
for n in os.listdir(tmp):
    os.remove(os.path.join(tmp, n))
os.rmdir(tmp)
print(out, k, 'frames')
