import sys, re
from docx import Document
from docx.shared import Cm, Pt
MD, PH, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
caps = {
 '01_s-class_si_v-class.jpg': ('Copertă — Mașini pentru nuntă', 'S-Class pentru miri și V-Class pentru invitați, de la aceeași companie.'),
 '02_s-class_exterior.jpg': ('Mercedes-Benz S-Class', 'Mașina mirilor, până la 3 pasageri.'),
 '03_s-class_salon_spate.jpg': ('S-Class — locurile din spate', 'Piele premium, ecrane pentru pasageri, apă la bord.'),
 '04_s-class_salon_fata.jpg': ('S-Class — salonul', 'Liniște și confort în ziua nunții.'),
 '05_v-class_exterior.jpg': ('Mercedes-Benz V-Class', 'Până la 6 pasageri: părinți, nași, invitați.'),
 '06_v-class_salon.jpg': ('V-Class — salonul', 'Fotolii din piele, măsuță, USB, apă.'),
 '07_v-class_salon_lateral.jpg': ('V-Class — ușa glisantă', 'Urcare ușoară, loc pentru rochia de mireasă.'),
 '08_pachete_nunta.jpg': ('Pachetele', 'Pachet Nuntă 300 € și Nuntă Combo 600 €, până la 8 ore.'),
 '09_banner_es-trans.jpg': ('Banner ES TRANS', 'Mercedes-Benz cu șofer pentru nunți, evenimente și transfer VIP.'),
}
d = Document(); st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(11)
d.add_heading('ES TRANS — anunț 999.md: mașini pentru nuntă', 0)
d.add_paragraph('Structură: 1) fotografiile în ordinea de publicare; 2) textul anunțului în română și rusă; 3) note interne (nu se publică).')
d.add_heading('1. Fotografii (prima = copertă)', 1)
for i, (fn, (t, c)) in enumerate(caps.items(), 1):
    d.add_heading(f'{i}. {t}', 2); d.add_picture(f'{PH}/{fn}', width=Cm(15)); d.add_paragraph(c); d.add_paragraph(f'Fișier: {fn}').runs[0].italic = True
md = open(MD).read()
body = md.split('---')
for sec in body[1:]:
    for line in sec.strip().splitlines():
        if line.startswith('## '): d.add_heading(line[3:], 1)
        elif line.startswith('**') and line.endswith('**'): d.add_heading(line.strip('*'), 3)
        elif line.strip(): d.add_paragraph(re.sub(r'\*\*', '', line))
head = body[0].strip().splitlines()[1:]
d.add_heading('Câmpurile formularului 999.md', 1)
for line in head:
    if line.strip(): d.add_paragraph(re.sub(r'\*\*', '', line))
d.save(OUT)
