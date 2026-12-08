"""Reels «Так можна їхати до Кишинева» — Cut 05.12 v5 unchanged (16.6 s) + hook title (0–3 s, top) +
fixed-place word-by-word subtitles (Sofia's VO, company voice) + end card with logo/CTA appended.
Usage: reel02.py [vo.wav captions.json]  — without args: PREVIEW with planned timings (no voice)."""
import sys, json, subprocess, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
from PIL import Image, ImageDraw, ImageFilter
import titles as T
import titles_v2b as B
import subs_fixed as S

SRC = '/home/user/footage/reel02/cut_v5.mp4'; BODY = 16.611; CARD = 4.0
HOOK = 'Поки інші трясуться в автобусі…'
PLAN = [  # planned slots (s) — replaced by real word timings once the VO is recorded
 (0.35, 3.0, 'Так виглядає дорога до Кишинева з нами.'),
 (3.5, 5.3, 'Хочете працювати, є столик.'),
 (5.65, 7.5, 'Телефон не сяде, є USB.'),
 (8.9, 10.3, 'Вода вже чекає в салоні.'),
 (10.45, 12.2, 'Можна спокійно нафарбуватися.'),
 (12.4, 13.9, 'І ніяких чужих людей поруч.'),
 (14.0, 16.5, 'А як захочеться поспати, плед і подушка теж тут.'),
 (16.7, 18.6, 'Напишіть нам у Direct дату й місто.'),
 (18.7, 20.5, 'Скажемо ціну і коли краще виїжджати.'),
]

def hook_png(p):
    img = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    g = np.zeros((700, 1080, 4), np.uint8); g[..., 3] = (np.linspace(1, 0, 700)**0.9*235)[:, None].astype(np.uint8)
    img.alpha_composite(Image.fromarray(g))
    f = T.font('Manrope-ExtraBold.ttf', 80); lines = B.wrap(HOOK, f, 1080-2*T.X0)
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    y = 300
    for l in lines:
        T.draw_tracked(ImageDraw.Draw(sh), (T.X0, y+4), l, f, (0, 0, 0, 190)); T.draw_tracked(ImageDraw.Draw(txt), (T.X0, y), l, f, T.WHITE); y += 94
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(7))); img = Image.alpha_composite(img, txt)
    img.save(p); return y

def card_png(p):
    card = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    lg = Image.open('/home/user/DirectorES/assets/brand/logo-lockup-light-nodesc.png').convert('RGBA')
    lg = lg.resize((640, int(lg.height*640/lg.width)), Image.LANCZOS); y0 = 640
    card.alpha_composite(lg, ((1080-lg.width)//2, y0))
    card.alpha_composite(B.centered('Трансфери Україна · Молдова', 'Manrope-SemiBold.ttf', 44), (0, y0+lg.height+10))
    card.save(p)

def words_even(text, a, b):
    tk = text.split(' '); st = (b-a)/len(tk); return [(w, round(a+i*st*0.8, 2)) for i, w in enumerate(tk)]

def main():
    total = BODY+CARD
    if len(sys.argv) > 2:
        vo, C = sys.argv[1], json.load(open(sys.argv[2])); subs = C['subs']; out = '/home/user/footage/reel02/ES_Reel02_Tak-mozhna-yikhaty_C_9x16.mp4'
    else:
        vo = None; out = '/home/user/footage/reel02/ES_Reel02_Tak-mozhna-yikhaty_C_PREVIEW-no-voice_9x16.mp4'
        subs = [dict(tokens=words_even(t, a, b), a=a-0.05, b=(PLAN[i+1][0]-0.08 if i+1 < len(PLAN) else total-0.3)) for i, (a, b, t) in enumerate(PLAN)]
    hook_png('/home/user/footage/reel02/hook.png'); card_png('/home/user/footage/reel02/card.png')
    g = np.zeros((900, 1080, 4), np.uint8); g[..., 3] = (np.linspace(0, 1, 900)**1.2*190)[:, None].astype(np.uint8)
    Image.fromarray(g).save('/home/user/footage/reel02/grad.png')
    ins = ['-i', SRC, '-loop', '1', '-t', '3.2', '-i', '/home/user/footage/reel02/hook.png',
           '-loop', '1', '-t', f'{CARD:.2f}', '-i', '/home/user/footage/reel02/card.png',
           '-loop', '1', '-t', f'{total:.2f}', '-i', '/home/user/footage/reel02/grad.png',
           '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'1080x{B.SUB_H}', '-r', '25', '-i', 'pipe:0']
    f = [f"[0:v]tpad=stop_mode=clone:stop_duration={CARD:.2f},split[a][b];[b]gblur=sigma=20,eq=brightness=-0.35[bb];"
         f"[a][bb]overlay=0:0:enable='gte(t,{BODY:.3f})'[base]",
         f"[1:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st=2.85:d=0.35:alpha=1[hk]",
         f"[base][hk]overlay=0:0:eof_action=pass[v1]",
         f"[2:v]format=rgba,fade=in:st=0.1:d=0.4:alpha=1,setpts=PTS+{BODY:.3f}/TB[cd]",
         f"[v1][cd]overlay=0:0:eof_action=pass:enable='gte(t,{BODY:.3f})'[v2]",
         f"[v2][3:v]overlay=0:1020[v3]", f"[v3][4:v]overlay=0:{B.SUB_Y}:eof_action=pass,fade=out:st={total-0.4:.2f}:d=0.4[vout]"]
    # audio: the cut's music (extended), ducked under the voice if there is one
    f.append(f"[0:a]apad=pad_dur={CARD:.2f},atrim=0:{total:.3f},afade=t=out:st={total-1.5:.2f}:d=1.5[mus]")
    if vo:
        ins += ['-i', vo]
        f.append("[5:a]asplit[v][sc];[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck];[duck][v]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[aout]")
    else:
        f.append("[mus]loudnorm=I=-14:TP=-1.5[aout]")
    cmd = ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[vout]', '-map', '[aout]', '-t', f'{total:.3f}',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fr in S.frames(subs, total, 25, 1080, B.SUB_H): pr.stdin.write(fr)
    pr.stdin.close(); assert pr.wait() == 0
    print('done', out, round(total, 2))

if __name__ == '__main__':
    main()
