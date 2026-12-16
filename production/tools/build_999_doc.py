# Build one docx per language: python3 build_999_doc.py <lang> <md> <photos_dir> <out.docx>
import sys, os, re
from docx import Document
from docx.shared import Cm, Pt
lang, MD, PH, OUT = sys.argv[1:5]
src = open(os.path.join(os.path.dirname(__file__), 'label_999_wedding.py')).read()
ns = {}; exec(src[src.index('L=['):src.index('CARD=')], ns)
cap = {n + '.jpg': tx[lang] for n, _, _, tx in ns['L']}
cap['02_pachete.jpg'] = {'ro': ('Pachetele', 'Pachet Nuntă 300 € (S-Class sau V-Class) și Nuntă Combo 600 €'), 'ru': ('Пакеты', 'Пакет «Свадьба» 300 € (S-Class или V-Class) и «Свадьба Комбо» 600 €')}[lang]
cap['13_banner_es-trans.jpg'] = ('Banner ES TRANS', 'Mercedes-Benz cu șofer pentru nunți, evenimente și transfer VIP')
T = {'ro': ('Fotografii (în ordinea publicării, prima = copertă)', 'Fișier'), 'ru': ('Фото (в порядке публикации, первое = обложка)', 'Файл')}[lang]
d = Document(); d.styles['Normal'].font.name = 'Arial'; d.styles['Normal'].font.size = Pt(11)
lines = open(MD).read().splitlines()
d.add_heading(lines[0].lstrip('# '), 0)
i = 1
while i < len(lines) and not lines[i].startswith('## '):
    if lines[i].strip(): d.add_paragraph(lines[i])
    i += 1
for l in lines[i:]:
    if l.startswith('## '): d.add_heading(l[3:], 1)
    elif l.strip(): d.add_paragraph(l)
d.add_heading(T[0], 1)
for k, fn in enumerate(sorted(os.listdir(PH)), 1):
    t, c = cap[fn]; d.add_heading(f'{k}. {t}', 2); d.add_picture(f'{PH}/{fn}', width=Cm(15)); d.add_paragraph(c)
    p = d.add_paragraph(f'{T[1]}: {fn}'); p.runs[0].italic = True
d.save(OUT)
