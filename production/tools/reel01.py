"""Reel 01 «Машина їде так плавно, що можна нафарбуватися» — footage 05.12.2026 (Canon, 1080x1920 after rotation).
Cuts on the bar of Mixkit «Cat Walk» (129 BPM, beat 0.4645 s), fixed-place word-by-word captions, logo outro."""
import sys, subprocess, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
from PIL import Image
import titles as T
import titles_v2b as B
import subs_fixed as S

R = '/home/user/footage/reel01/raw/'
OUT = '/home/user/footage/reel01/ES_Reel01_Makeup-smooth-ride_9x16.mp4'
BEAT = 60/129.2
MUSIC = '/home/user/footage/music/mixkit_371_Cat-Walk.mp3'; MOFF = 26.24      # drop lands on the first cut after the hook
SHOTS = [  # clip, in-point, beats
 ('C398', 1.0, 8),    # hook: lipstick close-up
 ('C378', 1.8, 4),    # she gets into the van
 ('C382', 0.5, 4),    # blanket, book
 ('C394', 11.1, 4),   # opens the mirror
 ('C395', 3.0, 4),    # mascara close-up
 ('C394', 33.0, 4),   # mascara
 ('C397', 1.0, 4),    # blush
 ('C398', 6.0, 4),    # lipstick
 ('C397', 15.0, 4),   # ready, smile
]
OUTRO = 8*BEAT
def b(k): return round(k*BEAT, 3)

def words(text, t0, t1):
    tk = text.split(' '); step = (t1-t0)/len(tk)
    return [(w, round(t0+i*step, 2)) for i, w in enumerate(tk)]

def main():
    ins, filt, t = [], [], 0.0
    for i, (c, a, n) in enumerate(SHOTS):
        d = n*BEAT
        ins += ['-ss', f'{a:.3f}', '-t', f'{d+0.1:.3f}', '-i', f'{R}{c}.mp4']
        filt.append(f'[{i}:v]scale=1080:1920:flags=lanczos,setsar=1,fps=25,trim=duration={d:.3f},setpts=PTS-STARTPTS,'
                    f'eq=contrast=1.04:saturation=1.06:gamma=1.01,unsharp=5:5:0.35[s{i}]')
        t += d
    body = t; n = len(SHOTS)
    filt.append(''.join(f'[s{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[body]')
    # outro: last frame look -> dark, logo lockup + direction + CTA
    total = body+OUTRO
    filt.append(f'[body]tpad=stop_mode=clone:stop_duration={OUTRO:.3f},'
                f"eq=brightness='-0.42*min(1,max(0,(t-{body:.3f})/0.5))':eval=frame,split[p1][p2];"
                f"[p2]gblur=sigma=18[pb];[p1][pb]overlay=0:0:enable='gte(t,{body:.3f})'[base]")
    lg = Image.open('/home/user/DirectorES/assets/brand/logo-lockup-light-nodesc.png').convert('RGBA')
    lg = lg.resize((640, int(lg.height*640/lg.width)), Image.LANCZOS)
    card = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    card.alpha_composite(lg, ((1080-lg.width)//2, 820))
    d1 = B.centered_rich('Україна 🇺🇦 · Молдова 🇲🇩', 'Manrope-ExtraBold.ttf', 60); card.alpha_composite(d1, (0, 820-150))
    d2 = B.centered('Трансфери до аеропорту Кишинева', 'Manrope-SemiBold.ttf', 44); card.alpha_composite(d2, (0, 820+lg.height+10))
    d3 = B.centered('Напишіть нам — забронюємо дату', 'Manrope-SemiBold.ttf', 40); card.alpha_composite(d3, (0, 820+lg.height+80))
    card.save('/home/user/footage/reel01/outro_card.png')
    ins += ['-loop', '1', '-t', f'{OUTRO:.3f}', '-i', '/home/user/footage/reel01/outro_card.png']; k = ins.count('-i')-1
    filt.append(f'[{k}:v]format=rgba,fade=in:st=0.25:d=0.4:alpha=1,setpts=PTS+{body:.3f}/TB[card]')
    filt.append(f"[base][card]overlay=0:0:eof_action=pass:enable='gte(t,{body:.3f})'[v1]")
    # captions: one fixed place, word by word (owner rule 07.12)
    subs = [
        dict(tokens=words('Машина їде так плавно, що можна нафарбуватися', 0.1, 1.3), a=0.1, b=b(8)-0.05),
        dict(tokens=words('Навіть туш — рівно', b(20)+0.1, b(21)+0.2), a=b(20)+0.05, b=b(28)-0.05),
        dict(tokens=words('І помада — точно по контуру', b(32)+0.1, b(33)+0.4), a=b(32)+0.05, b=b(36)-0.05),
        dict(tokens=words('Приїжджаєш уже готовою', b(36)+0.1, b(37)), a=b(36)+0.05, b=body-0.1),
    ]
    ins += ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'1080x{B.SUB_H}', '-r', '25', '-i', 'pipe:0']; k = ins.count('-i')-1
    filt.append(f'[{k}:v]format=rgba[subs]')
    # soft bottom gradient for legibility (no solid bars)
    g = np.linspace(0, 1, 900)**1.2*190
    grad = np.zeros((900, 1080, 4), np.uint8); grad[..., 3] = g[:, None].astype(np.uint8)
    Image.fromarray(grad).save('/home/user/footage/reel01/grad.png')
    ins += ['-loop', '1', '-t', f'{body:.3f}', '-i', '/home/user/footage/reel01/grad.png']; k = ins.count('-i')-1
    filt.append(f"[v1][{k}:v]overlay=0:1020:eof_action=pass:enable='lt(t,{body:.3f})'[v2]")
    filt.append(f'[v2][subs]overlay=0:{B.SUB_Y}:eof_action=pass,fade=out:st={total-0.5:.3f}:d=0.5[vout]')
    # music
    ins += ['-ss', f'{MOFF}', '-t', f'{total:.3f}', '-i', MUSIC]; k = ins.count('-i')-1
    filt.append(f'[{k}:a]afade=t=in:d=0.15,afade=t=out:st={total-1.6:.3f}:d=1.6,loudnorm=I=-14:TP=-1.5:LRA=9[aout]')
    cmd = ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(filt), '-map', '[vout]', '-map', '[aout]',
           '-t', f'{total:.3f}', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fr in S.frames(subs, total, 25, 1080, B.SUB_H): pr.stdin.write(fr)
    pr.stdin.close(); assert pr.wait() == 0
    print('done', OUT, round(total, 2), 's')

if __name__ == '__main__':
    main()
