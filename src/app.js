/* Twinkle — tiny progressive enhancement. No dependencies. */
(() => {
  const d = document, html = d.documentElement, $ = (s, r = d) => r.querySelector(s), $$ = (s, r = d) => [...r.querySelectorAll(s)];
  const AR = html.lang === 'ar';

  // concept switcher (prototype)
  const setTheme = t => { html.dataset.theme = t; try { localStorage.tw_theme = t } catch (e) {} $$('.concept [data-t]').forEach(b => b.setAttribute('aria-pressed', b.dataset.t === t)); };
  $$('.concept [data-t]').forEach(b => b.addEventListener('click', () => setTheme(b.dataset.t)));
  setTheme(html.dataset.theme || 'noir');

  // header solid on scroll
  const hdr = $('.hdr');
  const onScroll = () => { hdr && hdr.classList.toggle('is-solid', scrollY > 40); const bb = $('.buybar'); if (bb) bb.classList.toggle('show', scrollY > 600); };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // drawer
  const dr = $('.drawer');
  $$('[data-open-menu]').forEach(b => b.addEventListener('click', () => dr.classList.add('open')));
  $$('[data-close-menu]').forEach(b => b.addEventListener('click', () => dr.classList.remove('open')));

  // reveal on scroll
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target) } }), { rootMargin: '0px 0px -8% 0px' });
  $$('.rv').forEach(el => io.observe(el));

  // search
  const so = $('.search'), si = $('#q'), sr = $('#sres');
  let idx = null;
  const norm = s => (s || '').toLowerCase().normalize('NFKD').replace(/[ً-ٟ]/g, '').replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي');
  const card = p => `<a class="card" href="${p.u}"><div class="card__img"><img src="${p.t}" alt="" loading="lazy" width="480" height="480"></div><div><div class="card__in">${p.i || ''}</div><h3 class="card__name">${p.n}</h3><div class="card__price">${p.p}</div></div></a>`;
  const run = () => {
    const q = norm(si.value.trim());
    if (!q) { sr.innerHTML = ''; return; }
    const words = q.split(/\s+/);
    const hits = idx.filter(p => words.every(w => p.k.includes(w))).slice(0, 24);
    sr.innerHTML = hits.length ? `<div class="grid">${hits.map(card).join('')}</div>` : `<p class="muted">${AR ? 'مفيش نتايج، جرّب اسم البرند الأصلي' : 'No results — try the original brand name'}</p>`;
  };
  const openSearch = async () => {
    so.classList.add('open'); si.focus();
    if (!idx) { idx = await (await fetch(so.dataset.index)).json(); idx.forEach(p => p.k = norm(p.k)); }
    run();
  };
  $$('[data-open-search]').forEach(b => b.addEventListener('click', openSearch));
  $$('[data-close-search]').forEach(b => b.addEventListener('click', () => so.classList.remove('open')));
  si && si.addEventListener('input', () => idx && run());
  $$('.search__hint .chip').forEach(c => c.addEventListener('click', () => { si.value = c.textContent; run(); }));
  addEventListener('keydown', e => { if (e.key === 'Escape') { so && so.classList.remove('open'); dr && dr.classList.remove('open') } if (e.key === '/' && d.activeElement.tagName !== 'INPUT') { e.preventDefault(); openSearch() } });

  // collection filters
  const grid = $('#pgrid');
  if (grid) {
    const cards = $$('.card', grid), cnt = $('#count');
    let fam = 'all', sort = 'featured';
    const apply = () => {
      let n = 0;
      cards.forEach(c => { const ok = fam === 'all' || (c.dataset.f || '').includes(fam); c.hidden = !ok; if (ok) n++; });
      const sorted = [...cards].sort((a, b) => sort === 'low' ? a.dataset.p - b.dataset.p : sort === 'high' ? b.dataset.p - a.dataset.p : sort === 'az' ? a.dataset.n.localeCompare(b.dataset.n) : a.dataset.o - b.dataset.o);
      sorted.forEach(c => grid.appendChild(c));
      if (cnt) cnt.textContent = n;
    };
    $$('[data-fam]').forEach(b => b.addEventListener('click', () => { fam = b.dataset.fam; $$('[data-fam]').forEach(x => x.setAttribute('aria-pressed', x === b)); d.startViewTransition ? d.startViewTransition(apply) : apply(); }));
    const ss = $('#sort'); ss && ss.addEventListener('change', () => { sort = ss.value; d.startViewTransition ? d.startViewTransition(apply) : apply(); });
  }

  // product page: options + price + buy link
  const pdp = $('.pdp');
  if (pdp) {
    const data = JSON.parse($('#pdata').textContent);
    let type = data.types[0], size = null;
    const priceEl = $('#price'), buy = $$('[data-buy]'), szWrap = $('#sizes');
    const fmt = n => AR ? `${n.toLocaleString('en')} ج.م` : `EGP ${n.toLocaleString('en')}`;
    const ml = s => AR ? s.replace('ML', ' مل') : s.replace('ML', ' ml');
    const vial = s => { const ml = parseInt(s) || 40; const h = Math.min(30, 10 + ml / 5), w = Math.min(22, 10 + ml / 12); return `<span class="vial"><i style="--h:${h}px;--w:${w}px"></i></span>`; };
    const render = () => {
      const opts = data.sizes.filter(s => s.type === type);
      if (!opts.find(o => o.size === size)) size = (opts.find(o => o.size === '60ML') || opts[0] || {}).size;
      szWrap && (szWrap.innerHTML = opts.map(o => `<button class="size" aria-pressed="${o.size === size}" data-s="${o.size}">${vial(o.size)}<b>${ml(o.size)}</b><small>${fmt(o.price)}</small></button>`).join(''));
      $$('.size', szWrap || d).forEach(b => b.addEventListener('click', () => { size = b.dataset.s; render(); }));
      const cur = opts.find(o => o.size === size);
      if (cur && priceEl) priceEl.textContent = fmt(cur.price);
      const bl = $('#buylabel'); if (bl && cur) bl.textContent = (AR ? 'اطلب ' : 'Buy ') + ml(cur.size) + ' — ' + fmt(cur.price);
      buy.forEach(a => a.href = data.shop);
      const wa = $('#wa'); if (wa) wa.href = `https://wa.me/${data.wa}?text=${encodeURIComponent((AR ? 'عايز أطلب ' : 'I want to order ') + data.name + (cur ? ` (${type} ${cur.size})` : '') + ' ' + location.href)}`;
    };
    $$('[data-type]').forEach(b => b.addEventListener('click', () => { type = b.dataset.type; $$('[data-type]').forEach(x => x.setAttribute('aria-pressed', x === b)); render(); }));
    render();
    // gallery
    const main = $('.gallery__main img');
    $$('.gallery__thumbs button').forEach(b => b.addEventListener('click', () => { main.src = b.dataset.src; $$('.gallery__thumbs button').forEach(x => x.setAttribute('aria-current', x === b)); }));
  }
})();

/* ===== v2 motion layer (all optional, respects reduced motion) ===== */
(() => {
  const d = document, $ = (s, r = d) => r.querySelector(s), $$ = (s, r = d) => [...r.querySelectorAll(s)];
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const FINE = matchMedia('(hover:hover) and (pointer:fine)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

  // word-by-word reveal on section headings
  if (!RM) {
    const split = el => {
      let i = 0;
      const walk = n => [...n.childNodes].forEach(c => {
        if (c.nodeType === 3 && c.textContent.trim()) {
          const f = d.createDocumentFragment();
          c.textContent.split(/(\s+)/).forEach(w => {
            if (!w) return;
            if (/^\s+$/.test(w)) { f.append(w); return; }
            const s = d.createElement('span'); s.className = 'sw'; const k = d.createElement('i'); k.style.setProperty('--i', i++); k.textContent = w; s.append(k); f.append(s);
          });
          c.replaceWith(f);
        } else if (c.nodeType === 1) walk(c);
      });
      walk(el);
    };
    const hs = $$('.sec-head .display, .split .display, .anat .display, .band .display');
    hs.forEach(split);
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('sw-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px' });
    hs.forEach(h => io.observe(h));
  }

  // count-up numbers
  $$('[data-count]').forEach(el => {
    const raw = el.dataset.count, m = raw.match(/[\d.]+/); if (!m || RM) return;
    const n = parseFloat(m[0]), dec = (m[0].split('.')[1] || '').length, pre = raw.slice(0, m.index), post = raw.slice(m.index + m[0].length);
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return; io.disconnect();
      const t0 = performance.now(), dur = 1600;
      const step = t => { const k = clamp((t - t0) / dur), v = n * (1 - Math.pow(1 - k, 4)); el.textContent = pre + v.toFixed(dec) + post; if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    }));
    io.observe(el);
  });

  // scroll-linked: progress bar, hero parallax, anatomy story, velocity band
  const root = d.documentElement, hero = $('.hero'), anat = $('.anat'), vb = $('.vband'), vt = $('.vband__t');
  const st = anat ? $$('.anat__st', anat) : [], im = anat ? $$('.anat__img', anat) : [], num = anat && $('.anat__num', anat);
  let last = -1, ticking = false;
  const frame = () => {
    ticking = false;
    const y = scrollY, H = innerHeight;
    root.style.setProperty('--sp', clamp(y / Math.max(1, root.scrollHeight - H)));
    if (RM) return;
    if (hero) hero.style.setProperty('--hs', clamp(y / hero.offsetHeight));
    if (anat) {
      const r = anat.getBoundingClientRect(), p = clamp(-r.top / Math.max(1, r.height - H));
      anat.style.setProperty('--p', p.toFixed(4));
      const k = Math.min(st.length - 1, Math.floor(p * st.length * 0.999));
      if (k !== last) { last = k; st.forEach((s, i) => { s.classList.toggle('on', i === k); s.classList.toggle('past', i < k); }); im.forEach((m, i) => m.classList.toggle('on', i <= k)); if (num) num.textContent = '0' + (k + 1); }
    }
    if (vb && vt) {
      const r = vb.getBoundingClientRect();
      if (r.bottom > 0 && r.top < H) vt.style.setProperty('--vx', (-(H - r.top) * 0.45).toFixed(1) + 'px');
    }
  };
  const req = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
  addEventListener('scroll', req, { passive: true }); addEventListener('resize', req); frame();

  // custom cursor + magnetic buttons (mouse only)
  if (FINE && !RM) {
    const c = $('.cursor'); if (!c) return;
    let x = -100, y = -100, cx = x, cy = y;
    addEventListener('pointermove', e => { x = e.clientX; y = e.clientY; }, { passive: true });
    const loop = () => { cx += (x - cx) * 0.2; cy += (y - cy) * 0.2; c.style.setProperty('--cx', cx + 'px'); c.style.setProperty('--cy', cy + 'px'); requestAnimationFrame(loop); };
    loop();
    d.addEventListener('pointerover', e => {
      const t = e.target.closest('a,button,input,[role=button]');
      c.classList.toggle('is-view', !!(t && t.matches('.card,.tile,.band')));
      c.classList.toggle('is-link', !!(t && !t.matches('.card,.tile,.band')));
      c.classList.toggle('is-hidden', !!(t && t.matches('input')));
    });
    d.addEventListener('pointerleave', () => c.classList.add('is-hidden'));
    d.addEventListener('pointerenter', () => c.classList.remove('is-hidden'));
    $$('.btn').forEach(b => {
      b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * 0.25}px,${(e.clientY - r.top - r.height / 2) * 0.35}px)`; });
      b.addEventListener('pointerleave', () => { b.style.transform = ''; });
    });
  }
})();

/* anatomy: gold dust background + phone reveal */
(() => {
  const a = document.querySelector('.anat'); if (!a) return;
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const mob = matchMedia('(max-width:860px)');
  // phones: plain stacked cards that fade in as they arrive (no pinning)
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('seen'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
  a.querySelectorAll('.anat__st').forEach(s => io.observe(s));
  // desktop: hide the hint at the end
  addEventListener('scroll', () => { const r = a.getBoundingClientRect(); a.classList.toggle('done', r.bottom < innerHeight * 1.15); }, { passive: true });
  if (RM) return;
  const c = a.querySelector('.anat__dust'), x = c.getContext('2d');
  let W, H, run = false, ps = [];
  const size = () => { const r = c.getBoundingClientRect(), d = Math.min(devicePixelRatio, 2); W = r.width; H = r.height; c.width = W * d; c.height = H * d; x.setTransform(d, 0, 0, d, 0, 0);
    ps = Array.from({ length: mob.matches ? 28 : 60 }, () => ({ x: Math.random() * W, y: Math.random() * H, r: Math.random() * 1.8 + .4, v: Math.random() * .35 + .12, s: Math.random() * 6.28, a: Math.random() * .6 + .25 })); };
  let lastY = scrollY, push = 0;
  const tick = () => {
    if (!run) return;
    const dy = scrollY - lastY; lastY = scrollY; push = push * .9 + dy * .04;   // scrolling stirs the dust
    x.clearRect(0, 0, W, H);
    for (const p of ps) {
      p.y -= p.v + push; p.s += .01; p.x += Math.sin(p.s) * .3;
      if (p.y < -5) { p.y = H + 5; p.x = Math.random() * W; } if (p.y > H + 5) p.y = -5;
      x.globalAlpha = p.a * (.6 + .4 * Math.sin(p.s * 3)); x.fillStyle = '#e2c27f';
      x.beginPath(); x.arc(p.x, p.y, p.r, 0, 6.283); x.fill();
    }
    requestAnimationFrame(tick);
  };
  new IntersectionObserver(([e]) => { if (e.isIntersecting && !run) { run = true; size(); requestAnimationFrame(tick); } else if (!e.isIntersecting) run = false; }).observe(a);
  addEventListener('resize', () => run && size());
})();
