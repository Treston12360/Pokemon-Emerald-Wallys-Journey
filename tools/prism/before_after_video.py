#!/usr/bin/env python3
"""Before/after video from two runs of the same test script (Prism off / on), for Brennan.

Usage: before_after_video.py OFF_SHOTS_DIR ON_SHOTS_DIR OUT.mp4 FPS FRAME_GLOB [FRAME_GLOB...]

FRAME_GLOB: file name patterns in the shots folders, in order (e.g. 'v??.png' 'w0[0-5]?.png'); the frames are the
test's winshots (tools/prism/tests: one every 3 game frames = 20 a second at real speed).
The video: "Now" at real speed, "Black-White" at real speed, then both again at half speed; each frame is labelled.
Full size (the shots' own 1920x1080), H.264 CRF 18.
"""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

off, on, out, fps = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
pats = sys.argv[5:]
names = []
for p in pats:
    names += sorted(os.path.basename(n) for n in glob.glob(os.path.join(off, p)))
names = [n for n in names if os.path.exists(os.path.join(on, n))]
if not names:
    sys.exit('no frames')
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 44)


def label(im, text):
    im = im.convert('RGB')
    d = ImageDraw.Draw(im)
    x, y = 24, 18
    w = d.textlength(text, font=F)
    d.rectangle((x - 12, y - 8, x + w + 12, y + 56), fill=(0, 0, 0))
    d.text((x, y), text, font=F, fill=(255, 255, 255))
    return im


tmp = tempfile.mkdtemp(prefix='prismvid')
k = 0
for speed, rep in (('real speed', 1), ('half speed', 2)):
    for d, title in ((off, 'NOW'), (on, 'BLACK-WHITE')):
        for n in names:
            im = label(Image.open(os.path.join(d, n)), '%s  (%s)' % (title, speed))
            for _ in range(rep):
                im.save(os.path.join(tmp, 'f%05d.png' % k))
                k += 1
        last = os.path.join(tmp, 'f%05d.png' % (k - 1))
        for _ in range(fps):          # hold the last frame a second
            os.link(last, os.path.join(tmp, 'f%05d.png' % k))
            k += 1
subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(fps), '-i', os.path.join(tmp, 'f%05d.png'),
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out])
for f in os.listdir(tmp):
    os.remove(os.path.join(tmp, f))
os.rmdir(tmp)
print(out, k, 'frames')
