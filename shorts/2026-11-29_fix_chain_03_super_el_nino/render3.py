# render every scene to its own mp4 (2 workers), then concat
import sys, os, subprocess, math
from multiprocessing import Pool
import timeline3 as TLM
from timeline3 import TL, s, e
from PIL import ImageDraw, Image
import scenes3 as SC
from lib import finish, font, FONT_XB, W, H, FPS, YELLOW

TAG = "FIX CHAIN #3"

def frame_fn(name, a, b):
    T = b - a
    rel = lambda k, f=0.0: s(k) - a + f * (e(k) - s(k))
    if name == 'hook': return lambda t: SC.scene_hook(t, T)
    if name == 'india': return lambda t: SC.scene_india(t, T)
    if name == 'walker': return lambda t: SC.scene_walker(t, T, rel('L04'))
    if name == 'why': return lambda t: SC.scene_why(t, T)
    if name == 'bjerknes': return lambda t: SC.scene_bjerknes(t, T, rel('L06', 0.45))
    if name == 'dial': return lambda t: SC.scene_dial(t, T)
    if name == 'y1982': return lambda t: SC.scene_1982(t, T)
    if name == 'buoys': return lambda t: SC.scene_buoys(t, T)
    if name == 'now': return lambda t: SC.scene_now(t, T)
    if name == 'end': return lambda t: SC.scene_end(t, T, rel('L12'))

def tag(im):
    d = ImageDraw.Draw(im)
    d.text((925, 168), TAG, font=font(FONT_XB, 26), fill=YELLOW, anchor="rm", stroke_width=3, stroke_fill=(0, 0, 0))
    return im

CAPS = {'L03': ("Fix: a mathematician", ("mathematician",)), 'L04': ("a see-saw in the air", ("see-saw",)),
        'L08': ("nobody saw it coming", ("saw",)), 'L09': ("~70 buoys watching", ("buoys",)),
        'L10': ("~80% chance: still strong", ("strong",))}
from lib import caption
from PIL import Image as _I
def add_cap(im, tg):
    for k, (txt, hl) in CAPS.items():
        a0, a1 = TL[k]
        if a0 - 0.05 <= tg <= a1 + 0.15:
            al = int(255 * min(1, (tg - a0 + 0.05) / 0.2, (a1 + 0.15 - tg) / 0.2))
            lay = _I.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            caption(d, txt, 1370, 60, hl=hl, alpha=max(0, al), ss=1)
            im = im.convert('RGBA'); im.alpha_composite(lay); im = im.convert('RGB')
    return im

def render_scene(args):
    i, (name, a, b) = args
    n0 = int(round(a * FPS)); n1 = int(round(b * FPS))
    out = f'seg/{i:02d}_{name}.mp4'; tmp = out + '.tmp.mp4'
    fn = frame_fn(name, a, b)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for n in range(n0, n1):
        t = n / FPS - a
        im = add_cap(tag(finish(fn(t))), n / FPS)
        p.stdin.write(im.tobytes())
    p.stdin.close(); rc = p.wait()
    if rc == 0: os.replace(tmp, out)
    return out, n1 - n0

if __name__ == '__main__':
    os.makedirs('seg', exist_ok=True)
    only = sys.argv[1:]
    jobs = [(i, sc) for i, sc in enumerate(TLM.SCENES) if not only or sc[0] in only]
    # longest first for balance
    jobs.sort(key=lambda j: -(j[1][2] - j[1][1]))
    with Pool(2) as pool:
        for out, n in pool.imap_unordered(render_scene, jobs):
            print(out, n, flush=True)
    files = sorted(f for f in os.listdir('seg') if f.endswith('.mp4') and '.tmp' not in f)
    open('seg/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'seg/list.txt', '-c', 'copy', 'video_noaudio.mp4'])
    print('concat ok')
