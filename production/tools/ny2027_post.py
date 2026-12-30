"""Новорічний статичний пост 4:5 (2026-12-31) за референсом власника: вінтажна листівка, паперовий фон,
ілюстрація нашого V-Class з червоним бантом (AI, vidIQ GPT Image 2.6, за описом фото зйомки 29.11), напис українською.
Кольори бренду: #F6F4F2 (папір), #D6D0C4, #141417 (текст). Шрифт Manrope. Render: python3 ny2027_post.py"""
import base64, os, subprocess
ROOT = '/home/user/DirectorES'
W = '/home/user/footage/xmas/ny'
OUT = f'{ROOT}/assets/post-2026-12-31-novyi-rik/ES_NY2027_post_4x5.jpg'  # final = variant A (owner 2026-12-30)
ILLU = f'{ROOT}/assets/post-2026-12-31-novyi-rik/src_illustration_ai.jpg'
MAN = f'{ROOT}/assets/brand/fonts/Manrope-VariableFont_wght.ttf'
LOGO = f'{ROOT}/assets/brand/logo-lockup-dark-nodesc.png'  # dark lockup without descriptor (recoloured from logo-lockup-light-nodesc)
S = 2; IW, IH = 912, 768
# paper texture (2x): soft blotches + fine grain + fibres + rare warm flecks + light vignette, base between brand #F6F4F2 and #D6D0C4
PW, PH = 1080*S, 1350*S
def im(*a): subprocess.run(['convert', *a], check=True)
im('-size', f'{PW}x{PH}', 'xc:gray50', '+noise', 'Random', '-colorspace', 'gray', '-blur', '0x60', '-auto-level', '-level', '20%,80%', f'{W}/blotch.png')
im('-size', f'{PW}x{PH}', 'xc:gray50', '+noise', 'Gaussian', '-colorspace', 'gray', '-blur', '0x0.7', '-auto-level', '-level', '30%,70%', f'{W}/fine.png')
im('-size', f'{PW}x{PH}', 'xc:gray50', '+noise', 'Random', '-colorspace', 'gray', '-blur', '0x0.5', '-motion-blur', '0x18+25', '-auto-level', '-level', '45%,55%', f'{W}/fib.png')
im('-size', f'{PW}x{PH}', 'xc:gray50', '+noise', 'Random', '-colorspace', 'gray', '-threshold', '99.95%', '-negate', '-blur', '0x1.4', '-level', '70%,100%', f'{W}/flecks.png')
im('-size', f'{PW}x{PH}', 'xc:#EEE9E1', '(', f'{W}/blotch.png', '+level', '36%,64%', ')', '-compose', 'softlight', '-composite',
   '(', f'{W}/fine.png', '+level', '40%,60%', ')', '-compose', 'overlay', '-composite', '(', f'{W}/fib.png', '+level', '43%,57%', ')', '-compose', 'overlay', '-composite',
   '(', '-size', f'{PW}x{PH}', 'radial-gradient:#FFFFFF-#E4DCCF', ')', '-compose', 'multiply', '-composite',
   '(', f'{W}/flecks.png', '-fill', '#B8A98F', '-tint', '100', '+level', '75%,100%', ')', '-compose', 'multiply', '-composite', '-quality', '95', f'{W}/paper.jpg')
MW, MH = IW*S, IH*S  # deckled edge: blurred rect + noise, threshold -> alpha mask
subprocess.run(['convert', '-size', f'{MW}x{MH}', 'xc:black', '-fill', 'white', '-draw', f'rectangle 26,26 {MW-27},{MH-27}', '-blur', '0x10', f'{W}/base.png'], check=True)
subprocess.run(['convert', '-size', f'{MW}x{MH}', 'xc:gray50', '+noise', 'Random', '-colorspace', 'gray', '-blur', '0x2.5', '-auto-level', f'{W}/noise.png'], check=True)
subprocess.run(['convert', f'{W}/base.png', f'{W}/noise.png', '-compose', 'overlay', '-composite', '-threshold', '52%', '-blur', '0x0.7',
                '-alpha', 'copy', '-channel', 'RGB', '-evaluate', 'set', '100%', '+channel', f'PNG32:{W}/mask.png'], check=True)
MASK = "data:image/png;base64," + base64.b64encode(open(f"{W}/mask.png", "rb").read()).decode()  # CSS masks need same-origin: inline
BASE = f"""@font-face{{font-family:'Manrope';src:url('file://{MAN}');font-weight:200 800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:#EEE9E1 url('file://{W}/paper.jpg') 0 0/1080px 1350px}}
body{{font-family:'Manrope',sans-serif;color:rgba(20,20,23,.78);position:relative;-webkit-font-smoothing:antialiased;font-feature-settings:'lnum' 1}}
.logo{{position:absolute;left:50%;transform:translateX(-50%);top:92px;height:60px}}
.illu{{position:absolute;left:84px;top:204px;width:{IW}px;height:{IH}px;object-fit:cover;object-position:50% 62%;
  -webkit-mask-image:url('{MASK}');-webkit-mask-size:100% 100%}}
.blk{{position:absolute;left:84px;right:84px;top:1014px;bottom:84px}}
"""
# Text lockups (variants for owner's choice). Ukrainian only; Manrope only.
V = {
 'A': (""".row{display:flex;align-items:center;gap:28px} .row i{flex:1;height:1.5px;background:rgba(20,20,23,.45)}
.row span{font-size:28px;font-weight:600;letter-spacing:.42em;padding-left:.42em;text-transform:uppercase;white-space:nowrap}
.yr{text-align:center;font-size:196px;font-weight:200;letter-spacing:-.01em;line-height:.9;margin-top:22px}""",
       '<div class="blk"><div class="row"><i></i><span>З&nbsp;Новим роком</span><i></i></div><p class="yr">2027</p></div>'),
 'B': (""".rule{height:1.5px;background:#141417;opacity:.55}
.cols{display:flex;justify-content:space-between;align-items:flex-end;margin-top:34px}
.cols p{font-size:76px;font-weight:300;line-height:1.02;letter-spacing:-.02em}
.cols b{font-size:176px;font-weight:700;line-height:.78;letter-spacing:-.04em}
.sub{margin-top:26px;font-size:22px;font-weight:600;letter-spacing:.3em;text-transform:uppercase;opacity:.6}""",
       '<div class="blk"><div class="rule"></div><div class="cols"><p>З&nbsp;Новим<br>роком</p><b>2027</b></div></div>'),
 'C': (""".k{text-align:center;font-size:24px;font-weight:600;letter-spacing:.5em;padding-left:.5em;text-transform:uppercase;opacity:.7}
.h{text-align:center;font-size:92px;font-weight:300;letter-spacing:-.02em;line-height:1;margin-top:26px}
.y{display:flex;align-items:center;justify-content:center;gap:26px;margin-top:30px} .y i{width:90px;height:1.5px;background:#141417;opacity:.55}
.y span{font-size:40px;font-weight:600;letter-spacing:.5em;padding-left:.5em}""",
       '<div class="blk"><p class="k">ES&nbsp;TRANS вітає</p><p class="h">З&nbsp;Новим роком</p><div class="y"><i></i><span>2027</span><i></i></div></div>'),
}
js = f'{W}/shoot.js'
open(js, 'w').write("""const { chromium } = require(process.argv[2]);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
await p.goto('file://' + process.argv[3]); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
await p.screenshot({ path: process.argv[4] }); await b.close(); })();""")
pw = subprocess.run(['node', '-e', "console.log(require.resolve('playwright'))"], capture_output=True, text=True).stdout.strip()
import sys
for k in (sys.argv[1:] or ['A']):
    extra, body = V[k]
    open(f'{W}/post_{k}.html', 'w').write(f'<!doctype html><html lang="uk"><head><meta charset="utf-8"><style>{BASE}{extra}</style></head><body>'
        f'<img class="logo" src="file://{LOGO}"><img class="illu" src="file://{ILLU}">{body}</body></html>')
    subprocess.run(['node', js, pw, f'{W}/post_{k}.html', f'{W}/post_{k}.png'], check=True)
    out = OUT if k == 'A' else OUT.replace('.jpg', f'_{k}.jpg')
    subprocess.run(['convert', f'{W}/post_{k}.png', '-filter', 'Lanczos', '-resize', '1080x1350', '-sampling-factor', '4:4:4', '-quality', '95', out], check=True)
    print(out)
