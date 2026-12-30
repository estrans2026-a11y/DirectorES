"""Новорічний статичний пост 4:5 (2026-12-31) за референсом власника: вінтажна листівка, паперовий фон,
ілюстрація нашого V-Class з червоним бантом (AI, vidIQ GPT Image 2.6, за описом фото зйомки 29.11), напис українською.
Кольори бренду: #F6F4F2 (папір), #D6D0C4, #141417 (текст). Шрифт Manrope. Render: python3 ny2027_post.py"""
import base64, os, subprocess
ROOT = '/home/user/DirectorES'
W = '/home/user/footage/xmas/ny'
OUT = f'{ROOT}/assets/post-2026-12-31-novyi-rik/ES_NY2027_post_4x5.jpg'
ILLU = f'{ROOT}/assets/post-2026-12-31-novyi-rik/src_illustration_ai.jpg'
MAN = f'{ROOT}/assets/brand/fonts/Manrope-VariableFont_wght.ttf'
LOGO = f'{ROOT}/assets/brand/logo-full-dark.png'
S = 2; IW, IH = 912, 900
# paper grain + deckled-edge mask (2x)
subprocess.run(['convert', '-size', f'{1080*S}x{1350*S}', 'xc:gray50', '+noise', 'Gaussian', '-colorspace', 'gray', '-blur', '0x0.6',
                '-level', '35%,65%', f'{W}/grain.png'], check=True)
MW, MH = IW*S, IH*S  # deckled edge: blurred rect + noise, threshold -> alpha mask
subprocess.run(['convert', '-size', f'{MW}x{MH}', 'xc:black', '-fill', 'white', '-draw', f'rectangle 26,26 {MW-27},{MH-27}', '-blur', '0x10', f'{W}/base.png'], check=True)
subprocess.run(['convert', '-size', f'{MW}x{MH}', 'xc:gray50', '+noise', 'Random', '-colorspace', 'gray', '-blur', '0x2.5', '-auto-level', f'{W}/noise.png'], check=True)
subprocess.run(['convert', f'{W}/base.png', f'{W}/noise.png', '-compose', 'overlay', '-composite', '-threshold', '52%', '-blur', '0x0.7',
                '-alpha', 'copy', '-channel', 'RGB', '-evaluate', 'set', '100%', '+channel', f'PNG32:{W}/mask.png'], check=True)
MASK = "data:image/png;base64," + base64.b64encode(open(f"{W}/mask.png", "rb").read()).decode()  # CSS masks need same-origin: inline
html = f"""<!doctype html><html lang="uk"><head><meta charset="utf-8"><style>
@font-face{{font-family:'Manrope';src:url('file://{MAN}');font-weight:200 800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:#F6F4F2}}
body{{font-family:'Manrope',sans-serif;color:#141417;position:relative;-webkit-font-smoothing:antialiased}}
.paper{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(214,208,196,.38) 50%,rgba(214,208,196,.85) 100%)}}
.illu{{position:absolute;left:84px;top:84px;width:{IW}px;height:{IH}px;object-fit:cover;object-position:50% 60%;
  -webkit-mask-image:url('{MASK}');-webkit-mask-size:100% 100%;filter:saturate(.95)}}
.grain{{position:absolute;inset:0;width:100%;height:100%;mix-blend-mode:multiply;opacity:.10}}
.t{{position:absolute;left:84px;right:84px;text-align:center;text-transform:uppercase}}
.t1{{top:1028px;font-size:58px;font-weight:500;letter-spacing:.32em;padding-left:.32em}}
.t2{{top:1098px;font-size:104px;font-weight:600;letter-spacing:.12em;padding-left:.12em;line-height:1}}
.logo{{position:absolute;left:50%;transform:translateX(-50%);top:1238px;height:44px}}
</style></head><body><div class="paper"></div><img class="illu" src="file://{ILLU}">
<p class="t t1">З&nbsp;Новим</p><p class="t t2">2027&nbsp;роком</p><img class="logo" src="file://{LOGO}">
<img class="grain" src="file://{W}/grain.png"></body></html>"""
open(f'{W}/post.html', 'w').write(html)
js = f'{W}/shoot.js'
open(js, 'w').write("""const { chromium } = require(process.argv[2]);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
await p.goto('file://' + process.argv[3]); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
await p.screenshot({ path: process.argv[4] }); await b.close(); })();""")
pw = subprocess.run(['node', '-e', "console.log(require.resolve('playwright'))"], capture_output=True, text=True).stdout.strip()
subprocess.run(['node', js, pw, f'{W}/post.html', f'{W}/post.png'], check=True)
subprocess.run(['convert', f'{W}/post.png', '-filter', 'Lanczos', '-resize', '1080x1350', '-sampling-factor', '4:4:4', '-quality', '95', OUT], check=True)
print(OUT)
