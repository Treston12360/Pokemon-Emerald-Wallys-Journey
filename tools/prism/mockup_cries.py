#!/usr/bin/env python3
"""Project Prism P4 sample: today's cries vs Pokemon Showdown's (via PokeAPI/cries "latest", CC0 repo; the sounds are
(c) The Pokemon Company). Today's cries are the game's own files (sound/direct_sound_samples/cries/*.wav, 8-bit,
10,512 Hz for Gen 1-3, 13,379 Hz later) played as they are - the same as PokeAPI's "legacy" set.

usage: mockup_cries.py REPO CRIES_REPO OUTDIR
Writes OUTDIR/cries_compare.mp4 (1280x720, each Pokemon: today's cry, pause, Showdown's cry) and cries.txt (rates).
"""
import sys, os, subprocess, wave, struct
from PIL import Image, ImageDraw, ImageFont

REPO, CR, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
MONS = [('bulbasaur', 1), ('charizard', 6), ('pikachu', 25), ('ralts', 280), ('gardevoir', 282), ('zangoose', 335),
        ('rayquaza', 384), ('garchomp', 445), ('sprigatito', 906)]
RATE, FPS = 48000, 30
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
M = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)

def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=sample_rate', '-of', 'csv=p=0', p], capture_output=True, text=True)
    return int(r.stdout.split()[0])

def pcm(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(RATE), '-f', 's16le', '-'], capture_output=True, check=True)
    return r.stdout

def load_pal(p):
    lines = open(p).read().split()
    n = int(lines[2])
    return [tuple(int(v) for v in lines[3 + i * 3: 6 + i * 3]) for i in range(n)]

def sprite(name):
    d = os.path.join(REPO, 'graphics/pokemon', name)
    p = os.path.join(d, 'anim_front.png') if os.path.exists(os.path.join(d, 'anim_front.png')) else os.path.join(d, 'front.png')
    im = Image.open(p)
    pal = load_pal(os.path.join(d, 'normal.pal'))
    im = im.crop((0, 0, 64, 64))
    flat = []
    for c in pal: flat += list(c)
    im.putpalette(flat + [0] * (768 - len(flat)))
    rgba = im.convert('RGBA')
    px = rgba.load(); idx = im.load()
    for y in range(64):
        for x in range(64):
            if idx[x, y] == 0:
                px[x, y] = (0, 0, 0, 0)
    return rgba.resize((256, 256), Image.NEAREST)

silence = lambda s: b'\0\0' * int(RATE * s)
audio = b''
segs = []   # (start_s, end_s, name, part)
info = []
for name, num in MONS:
    a = os.path.join(REPO, 'sound/direct_sound_samples/cries', name + '.wav')
    b = os.path.join(CR, 'cries/pokemon/latest', '%d.ogg' % num)
    pa, pb = pcm(a), pcm(b)
    t0 = len(audio) / 2 / RATE
    audio += silence(0.5); s1 = len(audio) / 2 / RATE
    audio += pa; e1 = len(audio) / 2 / RATE
    audio += silence(0.7); s2 = len(audio) / 2 / RATE
    audio += pb; e2 = len(audio) / 2 / RATE
    audio += silence(0.9); t1 = len(audio) / 2 / RATE
    segs.append((t0, t1, name, s1, e1, s2, e2))
    info.append('%-11s today %5d Hz %.2f s   Showdown %5d Hz %.2f s' % (name, probe(a), e1 - s1, probe(b), e2 - s2))
with wave.open(os.path.join(OUT, 'cries.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(audio)
open(os.path.join(OUT, 'cries.txt'), 'w').write('\n'.join(info) + '\n')

fd = os.path.join(OUT, 'frames'); os.makedirs(fd, exist_ok=True)
total = len(audio) / 2 / RATE
cache = {}
for i in range(int(total * FPS) + 1):
    t = i / FPS
    seg = next((s for s in segs if s[0] <= t < s[1]), segs[-1])
    t0, t1, name, s1, e1, s2, e2 = seg
    fr = Image.new('RGB', (1280, 720), (236, 240, 232)); d = ImageDraw.Draw(fr)
    d.text((40, 30), 'Cries: today  vs  Black-White option (Pokemon Showdown)', font=M, fill=(20, 20, 20))
    if name not in cache: cache[name] = sprite(name)
    fr.paste(cache[name], (80, 200), cache[name])
    d.text((80, 470), name.title(), font=F, fill=(20, 20, 20))
    now_on = s1 - 0.1 <= t <= e1 + 0.1
    new_on = s2 - 0.1 <= t <= e2 + 0.1
    d.rounded_rectangle((420, 230, 1220, 330), 14, fill=(255, 214, 120) if now_on else (250, 250, 246), outline=(120, 120, 110))
    d.text((450, 245), 'today', font=M, fill=(20, 20, 20)); d.text((450, 285), "the game's cry (GBA quality)", font=S, fill=(60, 60, 60))
    d.rounded_rectangle((420, 370, 1220, 470), 14, fill=(150, 220, 160) if new_on else (250, 250, 246), outline=(120, 120, 110))
    d.text((450, 385), 'Black-White option', font=M, fill=(20, 20, 20)); d.text((450, 425), "Pokemon Showdown's cry (DS quality)", font=S, fill=(60, 60, 60))
    if now_on: d.text((1160, 255), '>>', font=M, fill=(20, 20, 20))
    if new_on: d.text((1160, 395), '>>', font=M, fill=(20, 20, 20))
    fr.save(os.path.join(fd, '%05d.png' % i))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(fd, '%05d.png'), '-i', os.path.join(OUT, 'cries.wav'),
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-shortest', os.path.join(OUT, 'cries_compare.mp4')], check=True)
print('ok', round(total, 1), 's')
