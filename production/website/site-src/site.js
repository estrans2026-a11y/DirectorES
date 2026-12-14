{
  // ---------- navigation: dropdowns + mobile menu ----------
  const dds = [...document.querySelectorAll('.dd')];
  const closeAll = (except) => dds.forEach(d => { if (d !== except) { d.querySelector('button').setAttribute('aria-expanded', 'false'); d.querySelector('.menu').hidden = true; } });
  dds.forEach(d => {
    const b = d.querySelector('button'), m = d.querySelector('.menu');
    b.addEventListener('click', e => { e.stopPropagation(); const open = b.getAttribute('aria-expanded') === 'true'; closeAll(d); b.setAttribute('aria-expanded', String(!open)); m.hidden = open; });
  });
  document.addEventListener('click', e => { if (!e.target.closest('.dd')) closeAll(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { closeAll(); const n = document.querySelector('.nav.open'); if (n) { n.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); burger.textContent = 'Меню'; } } });
  const burger = document.querySelector('.burger'), nav = document.querySelector('.nav');
  if (burger) burger.addEventListener('click', () => { const o = nav.classList.toggle('open'); burger.setAttribute('aria-expanded', String(o)); burger.textContent = o ? 'Закрити' : 'Меню'; });

  // ---------- price calculator (formula from the owner's internal calculator) ----------
  // Fuel and FX defaults: update 3x per month (owner). MDL/l, UAH/l, MDL per $, UAH per $.
  const P = { dMD: 30.38, bMD: 27.89, dUA: 94.64, bUA: 80.25, rMD: 18.63, rUA: 45.16 };
  const fuel = (L, tank, md, ua) => Math.min(L, tank) * md / P.rMD + Math.max(0, L - tank) * ua / P.rUA;
  const SAL = [[150, 50], [250, 90], [400, 150], [550, 200], [700, 250], [850, 300], [Infinity, 350]];
  const priceFrom = (km, cls, east) => {
    const tot = km * 2;
    if (cls === 'comfort') {
      const cost = fuel(tot * 6.75 / 100, 45, P.bMD, P.bUA) + (km >= 300 ? 70 : 40);
      return cost + SAL.find(t => km <= t[0])[1] * (east ? 1.5 : 1) + 50;
    }
    const v = (fuel(tot * 9.5 / 100, 70, P.dMD, P.dUA) + 100) * (east ? 2.55 : 2);
    return cls === 'premium' ? v * 1.1 : v;
  };
  const FIXED = { palanca: { comfort: 100, business: 150, premium: 165 }, starokozache: { comfort: 100, business: 150, premium: 165 }, mohyliv: { comfort: 300, business: 300, premium: 330 } };
  const CLS = { comfort: 'Комфорт (VW Passat)', business: 'Бізнес (Mercedes V-Class)', premium: 'Преміум (Mercedes S-Class)' };
  document.querySelectorAll('[data-calc]').forEach(f => {
    const $ = s => f.querySelector(s);
    const route = $('[name=route]'), km = $('[name=km]'), kmWrap = $('.kmwrap'), out = $('.result b'), lbl = $('.result span'), wa = $('.wa-send'), err = $('.err');
    const preset = location.hash === '#km' ? 'custom' : f.dataset.route; if (preset && route.querySelector(`option[value="${preset}"]`)) route.value = preset;
    const calc = () => {
      const cls = f.querySelector('[name=cls]:checked').value;
      const opt = route.selectedOptions[0];
      const fixed = opt.dataset.fixed;
      kmWrap.hidden = opt.value !== 'custom';
      let p = null, label;
      if (fixed) { p = FIXED[fixed][cls]; label = 'за авто, кордон → аеропорт Кишинева'; }
      else {
        const k = opt.value === 'custom' ? Number(km.value) : Number(opt.dataset.km);
        if (k > 0 && k < 3000) { p = priceFrom(k, cls, opt.dataset.east === '1'); label = `за авто, ≈${k} км`; }
        else label = 'вкажіть відстань, км';
      }
      err.hidden = !(opt.value === 'custom' && km.value && !(Number(km.value) > 0 && Number(km.value) < 3000));
      out.textContent = p ? 'від $' + Math.round(p) : '—';
      lbl.textContent = p ? label : label;
      const date = $('[name=date]').value, pax = $('[name=pax]').value;
      const msg = `Вітаю! Хочу трансфер: ${opt.textContent.trim()}${opt.value === 'custom' && km.value ? ' (' + km.value + ' км)' : ''}. Клас: ${CLS[cls]}.` + (date ? ` Дата: ${date}.` : '') + (pax ? ` Пасажирів: ${pax}.` : '') + (p ? ` На сайті ціна від $${Math.round(p)}.` : '');
      wa.href = 'https://wa.me/380733024813?text=' + encodeURIComponent(msg);
    };
    f.addEventListener('input', calc); f.addEventListener('change', calc);
    f.addEventListener('submit', e => e.preventDefault());
    calc();
  });

  // ---------- booking form on Contacts ----------
  const bf = document.querySelector('[data-booking]');
  if (bf) bf.addEventListener('submit', e => {
    e.preventDefault();
    const v = n => (bf.elements[n] && bf.elements[n].value || '').trim();
    const need = ['from', 'to', 'date', 'contact'];
    let ok = true;
    need.forEach(n => { const el = bf.elements[n]; const bad = !v(n); el.setAttribute('aria-invalid', String(bad)); if (bad) ok = false; });
    bf.querySelector('.err').hidden = ok;
    if (!ok) { bf.querySelector('[aria-invalid=true]').focus(); return; }
    const msg = `Вітаю! Заявка з сайту ES TRANS.\nМаршрут: ${v('from')} → ${v('to')}\nДата: ${v('date')}${v('time') ? ', ' + v('time') : ''}\nПасажири: ${v('pax') || '—'}\nКлас: ${v('cls')}\nДіти / тварини / багаж: ${v('extra') || '—'}\nКонтакт: ${v('contact')}`;
    const done = document.querySelector('.booking-done');
    done.querySelector('a').href = 'https://wa.me/380733024813?text=' + encodeURIComponent(msg);
    done.querySelector('pre').textContent = msg;
    bf.hidden = true; done.hidden = false; done.focus();
  });
}
