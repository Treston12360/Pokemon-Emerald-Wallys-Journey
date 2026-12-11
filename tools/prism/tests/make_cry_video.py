import numpy as np, wave, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
# make_cry_video.py OFF_DIR ON_DIR SHOT T0 T1 OUT.mp4 : the two runs' audio (cry.raw) from T0 to T1 s, same gain,
# each over its own screenshot, Now then Black-White, twice
off, on, shot, t0, t1, out = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
r = 42060
a = np.fromfile(off + '/cry.raw', dtype='<f4').reshape(-1, 2); b = np.fromfile(on + '/cry.raw', dtype='<f4').reshape(-1, 2)
A = a[int(t0 * r):int(t1 * r)]; B = b[int(t0 * r):int(t1 * r)]
g = 0.9 / max(np.abs(A).max(), np.abs(B).max())
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 44)
segs = []
for name, x, d, label in (('now', A, off, "NOW: today's cry (GBA)"), ('bw', B, on, "BLACK-WHITE: Showdown's cry")):
    pcm = (np.clip(x * g, -1, 1) * 32767).astype('<i2')
    w = wave.open('/tmp/cv_%s.wav' % name, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(r); w.writeframes(pcm.tobytes()); w.close()
    im = Image.open(d + '/shots/' + shot).convert('RGB'); dr = ImageDraw.Draw(im)
    tw = dr.textlength(label, font=F); dr.rectangle((12, 10, 36 + tw, 74), fill=(0, 0, 0)); dr.text((24, 16), label, font=F, fill=(255, 255, 255))
    im.save('/tmp/cv_%s.png' % name)
    subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-loop', '1', '-framerate', '10', '-i', '/tmp/cv_%s.png' % name, '-i', '/tmp/cv_%s.wav' % name,
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-tune', 'stillimage', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '/tmp/cv_%s.mp4' % name])
open('/tmp/cv_list.txt', 'w').write("file '/tmp/cv_now.mp4'\nfile '/tmp/cv_bw.mp4'\n" * 2)
subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', '/tmp/cv_list.txt', '-c', 'copy', out])
print(out, 'gain', round(g, 1))
