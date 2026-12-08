"""Reels «Так можна їхати до Кишинева» v2 — new edit from the 05.12 footage, shots follow the text.
Cuts on the beat of Mixkit #132 (120 BPM), slow push-in on every shot, split-screen for makeup,
hook title 0–2.5 s on the bus-outside-the-window shot, fixed word-by-word subtitles, logo end card.
Usage: reel02v2.py [vo.wav captions.json]  (without args: PREVIEW, subtitles on planned timings)"""
import sys, json, subprocess, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
from PIL import Image
import reel02 as R            # hook_png, card_png
import titles_v2b as B
import subs_fixed as S

C = '/home/user/footage/reel01/raw/'; P = '/home/user/footage/reel02/phone/'
HLG = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0:param=0.3,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
BEAT = 0.5
SHOTS = [  # (source, in, beats, hdr)
 (P+'IMG_2829.mov', 1.6, 5, True),    # bus passes outside, water + pillow inside — hook
 (C+'C378.mp4', 1.6, 4, False),       # gets into the van
 (C+'C384.mp4', 0.5, 3, False),       # laptop, typing
 (P+'IMG_7987.mov', 2.0, 3, False),   # phone call, lying on the pillow
 (P+'IMG_7994.mov', 0.3, 3, False),   # drinks water
 ('SPLIT', 0, 4, False),              # lipstick | mascara
 (P+'IMG_2827.mov', 3.0, 3, True),    # road through the windshield (moving)
 (C+'C388.mp4', 1.0, 5, False),       # sleeping, pillow + blanket
]
CARD = 4.0
MUSIC = '/home/user/footage/music/mixkit_132_Hazy-After-Hours.mp3'; MOFF = 12.36   # build-up -> drop on the first cut
PLAN = [
 (0.3, 2.9, 'А ви сідаєте в машину, де тільки свої.'),
 (4.55, 5.6, 'Попрацюйте.'),
 (6.05, 7.4, 'Поговоріть без чужих вух.'),
 (7.55, 8.9, 'Вода — під рукою.'),
 (9.05, 10.9, 'Можна навіть нафарбуватися.'),
 (11.05, 12.4, 'Дорогу беремо на себе,'),
 (12.5, 14.9, 'а ви відпочиньте: плед і подушка поруч.'),
 (15.1, 17.0, 'Напишіть у Direct дату й місто —'),
 (17.0, 18.7, 'скажемо ціну й коли краще виїжджати.'),
]

def push(d, z=0.06):
    # slow push-in: scale up over the shot, crop back to 1080x1920
    return (f"scale=w='trunc(1080*(1+{z}*t/{d:.3f})/2)*2':h='trunc(1920*(1+{z}*t/{d:.3f})/2)*2':eval=frame,"
            f"crop=1080:1920:(iw-1080)/2:(ih-1920)/2")

def main():
    body = sum(b for *_, b, _ in SHOTS)*BEAT; total = body+CARD
    ins, f, idx = [], [], 0
    for i, (src, a, n, hdr) in enumerate(SHOTS):
        d = n*BEAT
        if src == 'SPLIT':
            ins += ['-ss', '6.0', '-t', f'{d+0.2}', '-i', C+'C398.mp4', '-ss', '3.0', '-t', f'{d+0.2}', '-i', C+'C395.mp4']
            f.append(f"[{idx}:v]scale=1080:1920,crop=536:1920:300:0,setsar=1,fps=25[l{i}];[{idx+1}:v]scale=1080:1920,crop=536:1920:200:0,setsar=1,fps=25[r{i}];"
                     f"[l{i}][r{i}]hstack,pad=1080:1920:4:0:color=0xD6D0C4,trim=duration={d:.3f},setpts=PTS-STARTPTS,eq=contrast=1.04:saturation=1.05[s{i}]")
            idx += 2; continue
        ins += ['-ss', f'{a}', '-t', f'{d+0.2}', '-i', src]
        f.append(f"[{idx}:v]{HLG if hdr else ''}scale=1080:1920:flags=lanczos,setsar=1,fps=25,trim=duration={d:.3f},setpts=PTS-STARTPTS,"
                 f"{push(d)},eq=contrast=1.04:saturation=1.05[s{i}]")
        idx += 1
    n = len(SHOTS)
    f.append(''.join(f'[s{i}]' for i in range(n)) + f"concat=n={n}:v=1:a=0,tpad=stop_mode=clone:stop_duration={CARD:.2f},split[a][b];"
             f"[b]gblur=sigma=20,eq=brightness=-0.35[bb];[a][bb]overlay=0:0:enable='gte(t,{body:.3f})'[base]")
    R.hook_png('/home/user/footage/reel02/hook.png'); R.card_png('/home/user/footage/reel02/card.png')
    g = np.zeros((900, 1080, 4), np.uint8); g[..., 3] = (np.linspace(0, 1, 900)**1.2*190)[:, None].astype(np.uint8)
    Image.fromarray(g).save('/home/user/footage/reel02/grad.png')
    ins += ['-loop', '1', '-t', '2.6', '-i', '/home/user/footage/reel02/hook.png']; h = idx; idx += 1
    ins += ['-loop', '1', '-t', f'{CARD}', '-i', '/home/user/footage/reel02/card.png']; c = idx; idx += 1
    ins += ['-loop', '1', '-t', f'{total}', '-i', '/home/user/footage/reel02/grad.png']; gr = idx; idx += 1
    ins += ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'1080x{B.SUB_H}', '-r', '25', '-i', 'pipe:0']; sb = idx; idx += 1
    f += [f"[{h}:v]format=rgba,fade=out:st=2.25:d=0.3:alpha=1[hk]", "[base][hk]overlay=0:0:eof_action=pass[v1]",
          f"[{c}:v]format=rgba,fade=in:st=0.1:d=0.4:alpha=1,setpts=PTS+{body:.3f}/TB[cd]",
          f"[v1][cd]overlay=0:0:eof_action=pass:enable='gte(t,{body:.3f})'[v2]", f"[v2][{gr}:v]overlay=0:1020[v3]",
          f"[v3][{sb}:v]overlay=0:{B.SUB_Y}:eof_action=pass,fade=out:st={total-0.4:.2f}:d=0.4[vout]"]
    ins += ['-ss', f'{MOFF}', '-t', f'{total}', '-i', MUSIC]; mu = idx; idx += 1
    if len(sys.argv) > 2:
        vo, Cj = sys.argv[1], json.load(open(sys.argv[2])); subs = Cj['subs']; out = '/home/user/footage/reel02/ES_Reel02v2_Tak-mozhna-yikhaty_9x16.mp4'
        ins += ['-i', vo]
        f.append(f"[{mu}:a]afade=t=out:st={total-1.5:.2f}:d=1.5[m];[{idx}:a]asplit[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[dk];"
                 "[dk][v]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[aout]")
    else:
        out = '/home/user/footage/reel02/ES_Reel02v2_Tak-mozhna-yikhaty_PREVIEW-no-voice_9x16.mp4'
        subs = [dict(tokens=R.words_even(t, a, b), a=a-0.05, b=(PLAN[k+1][0]-0.08 if k+1 < len(PLAN) else total-0.3)) for k, (a, b, t) in enumerate(PLAN)]
        f.append(f"[{mu}:a]afade=t=out:st={total-1.5:.2f}:d=1.5,loudnorm=I=-14:TP=-1.5[aout]")
    cmd = ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[vout]', '-map', '[aout]', '-t', f'{total:.3f}',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fr in S.frames(subs, total, 25, 1080, B.SUB_H): pr.stdin.write(fr)
    pr.stdin.close(); assert pr.wait() == 0
    print('done', out, round(total, 2))

if __name__ == '__main__':
    main()
