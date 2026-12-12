# Textos y montaje del motor 3D (después de scene3d.py).
#   python3 engine/blender3d/compose.py <ep>            -> final.mp4 (+ cover.jpg si existe frames3d/cover.png)
#   python3 engine/blender3d/compose.py <ep> --slides   -> slide_XX.jpg (carrusel)
# Zona segura: todo el texto entre y 300 y 1380 y x 80–920 (lo tapan los botones de TikTok/Instagram).
import json, os, re, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ep = os.path.abspath(sys.argv[1]); args = sys.argv[2:]
S = json.load(open(os.path.join(ep, 'script.json'))); F3 = os.path.join(ep, 'frames3d')
W, H = 1080, 1920
GF = '/usr/share/fonts/truetype/google-fonts/'
HERE = os.path.dirname(os.path.abspath(__file__))
def font(name, size):
    for p in [os.path.join(HERE, '..', 'fonts', name), GF + name]:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)
ACC = {'oficial': (255, 196, 61), 'calma': (255, 214, 140), 'italia': (255, 214, 140), 'libreta': (255, 205, 90)}.get(S.get('account'), (255, 205, 90))
WHITE = (255, 255, 255)
TF = lambda s: font('Poppins-Bold.ttf', s)
SF = lambda s: font('Poppins-SemiBold.ttf', s) if os.path.exists(GF + 'Poppins-SemiBold.ttf') else font('Poppins-Bold.ttf', s)
BRAND = lambda s: ImageFont.truetype(GF + 'Lora-Italic-Variable.ttf', s)

def parts(line):  # "*acento*" -> [(texto, acento?)]
    out = []
    for i, p in enumerate(re.split(r'\*', line)):
        if p: out.append((p, i % 2 == 1))
    return out
def draw_rich(img, line, cx, y, f, upper=False, alpha=1.0, maxw=840):
    d = ImageDraw.Draw(img); segs = [(t.upper() if upper else t, a) for t, a in parts(line)]
    tw = sum(d.textlength(t, font=f) for t, _ in segs)
    while tw > maxw and f.size > 30:
        f = f.font_variant(size=int(f.size * 0.92)); tw = sum(d.textlength(t, font=f) for t, _ in segs)
    x = cx - tw / 2
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); xx = x
    for t, a in segs: ds.text((xx, y + 4), t, font=f, fill=(0, 0, 0, int(200 * alpha))); xx += d.textlength(t, font=f)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for t, a in segs:
        dl.text((x, y), t, font=f, fill=(*(ACC if a else WHITE), int(255 * alpha)), stroke_width=2, stroke_fill=(0, 0, 0, int(120 * alpha))); x += d.textlength(t, font=f)
    img.alpha_composite(lay); return f.size
def wrap(words, f, maxw, d):
    lines, cur = [], []
    for w in words:
        test = ' '.join([x for x, _ in cur + [(w, 0)]])
        if cur and d.textlength(test.replace('*', ''), font=f) > maxw: lines.append(cur); cur = []
        cur.append((w, 0))
    if cur: lines.append(cur)
    return lines
def subtitles(img, text, active, y0=1180, size=52, maxw=840, alpha=1.0):
    """frase entera; palabras ya dichas en blanco, la activa en caja de acento, las que vienen atenuadas."""
    d = ImageDraw.Draw(img); f = SF(size); words = text.split()
    lines = wrap(words, f, maxw, d); lh = int(size * 1.32); k = 0
    y = y0 + max(0, (3 - len(lines))) * 0
    band = Image.new('RGBA', img.size, (0, 0, 0, 0)); db = ImageDraw.Draw(band)
    db.rounded_rectangle((90, y - 22, 990, y + lh * len(lines) + 14), 34, fill=(0, 0, 0, int(105 * alpha)))
    img.alpha_composite(band.filter(ImageFilter.GaussianBlur(10)))
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for ln in lines:
        txt = ' '.join(w for w, _ in ln).replace('*', ''); x = W / 2 - d.textlength(txt, font=f) / 2
        for w, _ in ln:
            acc = w.startswith('*') or w.endswith('*') or '*' in w; ww = w.replace('*', '')
            wl = d.textlength(ww, font=f)
            if k == active:
                dl.rounded_rectangle((x - 10, y - 4, x + wl + 10, y + lh - 8), 14, fill=(*ACC, int(235 * alpha))); col = (20, 20, 24, int(255 * alpha))
            elif active is not None and k > active: col = (255, 255, 255, int(120 * alpha))
            else: col = (*(ACC if acc else WHITE), int(255 * alpha))
            dl.text((x, y), ww, font=f, fill=col); x += wl + d.textlength(' ', font=f); k += 1
        y += lh
    img.alpha_composite(lay)
def title_block(img, lines, y=330, size=92, alpha=1.0):
    for ln in lines or []:
        s = draw_rich(img, ln, W / 2, y, TF(size), upper=True, alpha=alpha); y += int(s * 1.18)
def end_card(img, sc, alpha=1.0):
    d = ImageDraw.Draw(img); f = BRAND(150); t = 'Valkyra'; tw = d.textlength(t, font=f)
    g = Image.new('RGBA', img.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(g); dg.text((W / 2 - tw / 2, 860), t, font=f, fill=(255, 190, 90, int(160 * alpha)))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(18))); ImageDraw.Draw(img).text((W / 2 - tw / 2, 860), t, font=f, fill=(255, 205, 110, int(255 * alpha)))
    y = 1060
    for i, p in enumerate(sc.get('pills', ['SÍGUENOS', 'GUÁRDALO'])):
        fp = TF(44); pw = d.textlength(p, font=fp) + 80; lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        if i == 0: dl.rounded_rectangle((W / 2 - pw / 2, y, W / 2 + pw / 2, y + 84), 42, outline=(*ACC, int(255 * alpha)), width=5); col = (*ACC, int(255 * alpha))
        else: dl.rounded_rectangle((W / 2 - pw / 2, y, W / 2 + pw / 2, y + 84), 42, fill=(*ACC, int(255 * alpha))); col = (20, 20, 24, int(255 * alpha))
        dl.text((W / 2 - (pw - 80) / 2, y + 12), p, font=fp, fill=col); img.alpha_composite(lay); y += 110

items = S.get('scenes') or S.get('slides')
if '--slides' in args:
    for i, sc in enumerate(items):
        img = Image.open(os.path.join(F3, f's_{i + 1:02d}.png')).convert('RGBA').resize((W, H), Image.LANCZOS)
        if sc.get('set', {}).get('type') == 'end': end_card(img, sc)
        title_block(img, sc.get('title'), y=sc.get('titleY', 330), size=sc.get('titleSize', 88))
        if sc.get('caption'): subtitles(img, sc['caption'], None, y0=sc.get('capY', 1190), size=54)
        img.convert('RGB').save(os.path.join(ep, f'slide_{i + 1:02d}.jpg'), quality=92); print('ok slide', i + 1)
    sys.exit(0)

T = json.load(open(os.path.join(ep, 'timing.json'))); D = T['duration']
# 1) fondo 3D: 7,5 fps -> 30 fps interpolado y escalado
bg = os.path.join(F3, 'bg.mp4')
if not os.path.exists(bg) or '--rebg' in args:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '7.5', '-i', os.path.join(F3, 'f_%04d.png'), '-vf',
                    "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale=1080:1920:flags=lanczos", '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', bg], check=True)
# 2) audio
aud = next((os.path.join(ep, a) for a in ['mix.m4a', 'mix.wav', 'mix_tmp.wav', 'voice_music.mp3', 'voice.mp3'] if os.path.exists(os.path.join(ep, a))), None)
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', bg, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc_cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-']
if aud: enc_cmd += ['-i', aud, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11']
enc_cmd += ['-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-t', f'{D:.3f}', '-movflags', '+faststart', os.path.join(ep, 'final.mp4')]
enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
def scene_at(t):
    for i in range(len(T['scenes'])):
        nxt = T['scenes'][i + 1]['start'] if i + 1 < len(T['scenes']) else D + 1
        if t < nxt: return i
    return len(T['scenes']) - 1
n = int(D * 30); fi = 0
while fi < n:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    t = fi / 30; i = scene_at(t); st = T['scenes'][i]; sc = items[i]
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
    nxt = T['scenes'][i + 1]['start'] if i + 1 < len(T['scenes']) else D + 1
    a_in = min(1, (t - st['start']) / 0.25) if i > 0 else 1.0
    if sc.get('set', {}).get('type') == 'end': end_card(img, sc, alpha=min(1, (t - st['start']) / 0.4))
    title_block(img, sc.get('title'), y=sc.get('titleY', 330), size=sc.get('titleSize', 92), alpha=a_in)
    if sc.get('captions', True) and sc.get('say'):
        words = sc['say'].split(); act = 0
        for k, (w, wt) in enumerate(st['words']):
            if t >= wt: act = k
        act = min(act, len(words) - 1) if t <= st.get('end_speech', st['end']) + 0.3 else len(words)
        subtitles(img, sc['say'], act, y0=sc.get('capY', 1180), alpha=a_in)
    # fundido a negro corto en el cambio de escena
    k = 1.0
    if i > 0 and t - st['start'] < 0.12: k = (t - st['start']) / 0.12
    if nxt - t < 0.12 and i + 1 < len(T['scenes']): k = min(k, (nxt - t) / 0.12)
    out = img.convert('RGB')
    if k < 1: out = Image.blend(Image.new('RGB', (W, H)), out, max(0, k))
    enc.stdin.write(out.tobytes()); fi += 1
enc.stdin.close(); enc.wait(); dec.wait()
print('ok final.mp4')
cv = os.path.join(F3, 'cover.png')
if os.path.exists(cv):
    img = Image.open(cv).convert('RGBA').resize((W, H), Image.LANCZOS); c = S.get('cover', {})
    title_block(img, c.get('title') or items[0].get('title'), y=c.get('y', 360), size=c.get('size', 104))
    img.convert('RGB').save(os.path.join(ep, 'cover.jpg'), quality=92); print('ok cover.jpg')
