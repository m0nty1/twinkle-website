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

/* ===== v4: interactions + customer tools ===== */
(() => {
  const d = document, html = d.documentElement, $ = (s, r = d) => r.querySelector(s), $$ = (s, r = d) => [...r.querySelectorAll(s)];
  const AR = html.lang === 'ar', RM = matchMedia('(prefers-reduced-motion: reduce)').matches, FINE = matchMedia('(hover:hover) and (pointer:fine)').matches;
  const main = $('#main'), WA = main ? main.dataset.wa : '';
  const store = { get: k => { try { return JSON.parse(localStorage[k] || '[]') } catch (e) { return [] } }, set: (k, v) => { try { localStorage[k] = JSON.stringify(v) } catch (e) {} } };
  let IDX = null;
  const idx = async () => IDX || (IDX = await (await fetch(main.dataset.idx)).json());
  const toast = msg => { let t = $('.toast'); if (!t) { t = d.createElement('div'); t.className = 'toast'; t.setAttribute('role', 'status'); d.body.append(t); } t.textContent = msg; t.classList.add('show'); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('show'), 1800); };
  const heart = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10Z"/></svg>';
  const cardHTML = p => `<a class="card" href="${p.u}"><div class="card__img"><img src="${p.t}" alt="" loading="lazy" width="480" height="480"><button class="fav" type="button" data-fav="${p.s}" aria-pressed="false" aria-label="fav">${heart}</button></div><div><div class="card__in">${p.i || ''}</div><h3 class="card__name">${p.n}</h3><div class="card__price">${p.p}</div></div></a>`;

  /* --- favourites --- */
  const favs = () => store.get('tw_fav');
  const paintFavs = (bump) => {
    const f = favs();
    $$('[data-fav]').forEach(b => b.setAttribute('aria-pressed', f.includes(b.dataset.fav)));
    $$('.fav-count').forEach(c => { c.hidden = !f.length; c.textContent = f.length; if (bump) { c.classList.remove('pop'); void c.offsetWidth; c.classList.add('pop'); } });
  };
  d.addEventListener('click', e => {
    const b = e.target.closest('[data-fav]'); if (!b) return;
    e.preventDefault(); e.stopPropagation();
    const s = b.dataset.fav, f = favs(), on = !f.includes(s);
    store.set('tw_fav', on ? [s, ...f] : f.filter(x => x !== s));
    paintFavs(true); toast(on ? (AR ? 'اتحفظ في المفضلة' : 'Saved to favourites') : (AR ? 'اتشال من المفضلة' : 'Removed from favourites'));
    if (!on && $('#favgrid')) renderFavs();
  }, true);
  paintFavs();
  const renderFavs = async () => {
    const g = $('#favgrid'); if (!g) return;
    const f = favs(), all = await idx(), items = f.map(s => all.find(p => p.s === s)).filter(Boolean);
    g.innerHTML = items.map(cardHTML).join(''); $('.favs__empty').hidden = !!items.length;
    const w = $('#favwa'); w.hidden = !items.length;
    w.href = `https://wa.me/${WA}?text=${encodeURIComponent((AR ? 'عايز أسأل على دول:\n' : 'I would like to ask about:\n') + items.map(p => '- ' + p.n + ' ' + location.origin + p.u).join('\n'))}`;
    paintFavs(); reveal(g);
  };
  renderFavs();

  /* --- recently viewed --- */
  const seen = $('.seen');
  if (seen) {
    const cur = seen.dataset.seen;
    let list = store.get('tw_seen');
    if (cur) { list = [cur, ...list.filter(x => x !== cur)].slice(0, 12); store.set('tw_seen', list); }
    const show = list.filter(x => x !== cur);
    if (show.length >= 2) idx().then(all => {
      const items = show.map(s => all.find(p => p.s === s)).filter(Boolean); if (items.length < 2) return;
      $('[data-seen-rail]', seen).innerHTML = items.map(cardHTML).join(''); seen.hidden = false; paintFavs(); reveal(seen); railify($('.rail', seen));
    });
  }

  /* --- share --- */
  $$('[data-share]').forEach(b => b.addEventListener('click', async () => {
    const data = { title: d.title, url: location.href };
    if (navigator.share) { try { await navigator.share(data) } catch (e) {} return; }
    try { await navigator.clipboard.writeText(location.href); toast(AR ? 'اتنسخ اللينك' : 'Link copied'); } catch (e) {}
  }));

  /* --- branches: open now (Cairo time) --- */
  const cairoHour = () => { const p = new Intl.DateTimeFormat('en-GB', { timeZone: 'Africa/Cairo', hour: 'numeric', minute: 'numeric', hour12: false }).formatToParts(new Date()); const h = +p.find(x => x.type === 'hour').value, m = +p.find(x => x.type === 'minute').value; return h + m / 60; };
  $$('.open-badge').forEach(b => { const [o, c] = b.dataset.open.split('-').map(Number), h = cairoHour(), open = h >= o && h < c; b.textContent = open ? (AR ? 'مفتوح دلوقتي' : 'Open now') : (AR ? 'مقفول دلوقتي' : 'Closed now'); b.classList.toggle('closed', !open); });

  /* --- help me choose quiz --- */
  const quiz = $('.quiz');
  if (quiz) {
    const qs = $$('.q', quiz), ans = [], back = $('.quiz__back', quiz), bar = $('.quiz__bar', quiz), res = $('.quiz__res', quiz), form = $('.quiz__form', quiz);
    let step = 0;
    const go = n => { step = n; qs.forEach((q, i) => q.hidden = i !== n); back.hidden = n === 0; $('#qn').textContent = n + 1; bar.style.setProperty('--qp', (n + 1) / qs.length); };
    const finish = async () => {
      const [who, fam, when, budget] = ans, all = await idx();
      const nightF = ['oud', 'sweet', 'spicy', 'woody'], dayF = ['fresh', 'floral'];
      const scored = all.filter(p => !/accessories/.test(p.c)).map(p => {
        let sc = 0;
        if (who !== 'any') { if (p.c.includes(who)) sc += 4; else if (p.c.includes('unisex')) sc += 2; else sc -= 6; }
        if (p.f.includes(fam)) sc += 5;
        if (when === 'night' && nightF.some(x => p.f.includes(x))) sc += 2;
        if (when === 'day' && dayF.some(x => p.f.includes(x))) sc += 2;
        if (budget !== 'any' && p.v > +budget) sc -= 8;
        sc += p.b * 1.5;
        return [sc + Math.random() * .5, p];
      }).sort((a, b) => b[0] - a[0]).slice(0, 8).map(x => x[1]);
      form.hidden = true; bar.style.setProperty('--qp', 1); $('.quiz__step', quiz).hidden = true;
      $('#qres').innerHTML = scored.map(cardHTML).join(''); res.hidden = false; paintFavs(); reveal(res);
      const labels = qs.map((q, i) => $(`[data-v="${ans[i]}"]`, q).textContent);
      $('#qwa').href = `https://wa.me/${WA}?text=${encodeURIComponent((AR ? 'جاوبت على أسئلة الموقع: ' : 'My quiz answers: ') + labels.join('، ') + (AR ? '. تنصحوني بإيه؟' : '. What do you recommend?'))}`;
      res.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'start' });
    };
    $$('.q__opt', quiz).forEach(o => o.addEventListener('click', () => {
      const q = +o.closest('.q').dataset.q; ans[q] = o.dataset.v;
      $$('.q__opt', o.parentNode).forEach(x => x.classList.toggle('on', x === o));
      setTimeout(() => q < qs.length - 1 ? go(q + 1) : finish(), 260);
    }));
    back.addEventListener('click', () => go(Math.max(0, step - 1)));
    $('[data-q-again]', quiz).addEventListener('click', () => { ans.length = 0; $$('.q__opt', quiz).forEach(x => x.classList.remove('on')); res.hidden = true; form.hidden = false; $('.quiz__step', quiz).hidden = false; go(0); scrollTo({ top: 0, behavior: 'smooth' }); });
    go(0);
  }

  /* --- staggered card entrance --- */
  function reveal(root = d) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -5% 0px' });
    $$('.grid .card:not(.in), .rail .card:not(.in)', root).forEach(c => { const sib = [...c.parentNode.children]; c.style.setProperty('--d', Math.min(sib.indexOf(c) % 8, 7)); io.observe(c); });
  }
  if (RM) $$('.card').forEach(c => c.classList.add('in')); else reveal();

  /* --- rails: arrows, mouse drag, progress --- */
  function railify(r) {
    if (!r || r._ok) return; r._ok = true;
    const prog = d.createElement('div'); prog.className = 'rail-prog'; prog.innerHTML = '<i></i>'; r.after(prog);
    const upd = () => { const max = r.scrollWidth - r.clientWidth; const x = Math.abs(r.scrollLeft); prog.style.setProperty('--rp', max > 0 ? Math.max(.08, (x + r.clientWidth) / r.scrollWidth) : 1); if (nav) { nav.children[0].disabled = x < 4; nav.children[1].disabled = x > max - 4; } };
    let nav = null;
    const head = r.parentNode.querySelector('.sec-head');
    if (head) {
      nav = d.createElement('div'); nav.className = 'rail-nav';
      const arr = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M5 12h14m-5-5 5 5-5 5"/></svg>';
      nav.innerHTML = `<button type="button" data-dir="-1" aria-label="prev">${arr}</button><button type="button" data-dir="1" aria-label="next">${arr}</button>`;
      head.append(nav);
      nav.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const dir = +b.dataset.dir * (html.dir === 'rtl' ? -1 : 1); r.scrollBy({ left: dir * r.clientWidth * .8, behavior: 'smooth' }); });
    }
    r.addEventListener('scroll', upd, { passive: true }); addEventListener('resize', upd); upd();
    if (FINE) {
      let down = false, sx = 0, sl = 0, moved = 0;
      r.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse' || e.button) return; down = true; moved = 0; sx = e.clientX; sl = r.scrollLeft; });
      addEventListener('pointermove', e => { if (!down) return; const dx = e.clientX - sx; moved = Math.max(moved, Math.abs(dx)); if (moved > 6) { r.classList.add('is-drag'); r.scrollLeft = sl - dx; } });
      addEventListener('pointerup', () => { if (!down) return; down = false; setTimeout(() => r.classList.remove('is-drag'), 0); });
      r.addEventListener('click', e => { if (moved > 6) { e.preventDefault(); e.stopPropagation(); } }, true);
      r.addEventListener('dragstart', e => e.preventDefault());
    }
  }
  $$('.rail').forEach(railify);

  /* --- header: hide on scroll down, show on scroll up --- */
  const hdr = $('.hdr'); let ly = scrollY;
  addEventListener('scroll', () => { const y = scrollY; if (hdr && !$('.drawer.open') && !$('.search.open')) hdr.classList.toggle('is-hidden', y > ly && y > 300); ly = y; }, { passive: true });

  if (RM) return;
  /* --- hero: mouse light, parallax, dust --- */
  const hero = $('.hero');
  if (hero) {
    if (FINE) hero.addEventListener('pointermove', e => { const r = hero.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height; hero.style.setProperty('--mx', x * 100 + '%'); hero.style.setProperty('--my', y * 100 + '%'); hero.style.setProperty('--px', (x - .5).toFixed(3)); hero.style.setProperty('--py', (y - .5).toFixed(3)); });
    const c = $('.hero__dust', hero);
    if (c) {
      const x = c.getContext('2d'); let W, H, ps = [], run = false;
      const size = () => { const dp = Math.min(devicePixelRatio, 2); W = c.offsetWidth; H = c.offsetHeight; c.width = W * dp; c.height = H * dp; x.setTransform(dp, 0, 0, dp, 0, 0); ps = Array.from({ length: W < 600 ? 26 : 55 }, () => ({ x: Math.random() * W, y: Math.random() * H, r: Math.random() * 1.6 + .3, v: Math.random() * .3 + .08, s: Math.random() * 6.3, a: Math.random() * .55 + .2 })); };
      const tick = () => { if (!run) return; x.clearRect(0, 0, W, H); for (const p of ps) { p.y -= p.v; p.s += .012; p.x += Math.sin(p.s) * .25; if (p.y < -4) { p.y = H + 4; p.x = Math.random() * W; } x.globalAlpha = p.a * (.55 + .45 * Math.sin(p.s * 3)); x.fillStyle = '#f0d49a'; x.beginPath(); x.arc(p.x, p.y, p.r, 0, 6.283); x.fill(); } requestAnimationFrame(tick); };
      new IntersectionObserver(([e]) => { run = e.isIntersecting; if (run) { size(); requestAnimationFrame(tick); } }).observe(hero);
      addEventListener('resize', () => run && size());
    }
  }
  /* --- 3D tilt + shine (mouse only) --- */
  if (FINE) {
    d.addEventListener('pointermove', e => {
      const el = e.target.closest && e.target.closest('.tile,.card__img,.finder-cta'); if (!el) return;
      const r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      el.style.setProperty('--gx', x * 100 + '%'); el.style.setProperty('--gy', y * 100 + '%');
      if (!el.matches('.finder-cta')) { el.style.setProperty('--ry', ((x - .5) * 8).toFixed(2) + 'deg'); el.style.setProperty('--rx', ((.5 - y) * 8).toFixed(2) + 'deg'); }
    }, { passive: true });
    d.addEventListener('pointerout', e => { const el = e.target.closest && e.target.closest('.tile,.card__img'); if (el && !el.contains(e.relatedTarget)) { el.style.setProperty('--rx', '0deg'); el.style.setProperty('--ry', '0deg'); } });
  }
  /* --- product page: hover zoom, image swap, price bump --- */
  const gm = $('.gallery__main');
  if (gm) {
    const img = $('img', gm);
    if (FINE) {
      gm.addEventListener('pointermove', e => { const r = gm.getBoundingClientRect(); img.style.transformOrigin = `${(e.clientX - r.left) / r.width * 100}% ${(e.clientY - r.top) / r.height * 100}%`; });
      gm.addEventListener('pointerenter', () => gm.classList.add('zoom')); gm.addEventListener('pointerleave', () => gm.classList.remove('zoom'));
    }
    $$('.gallery__thumbs button').forEach(b => b.addEventListener('click', () => { img.classList.add('swap'); setTimeout(() => img.classList.remove('swap'), 60); }, true));
    const pr = $('#price');
    if (pr) new MutationObserver(() => { pr.classList.remove('bump'); void pr.offsetWidth; pr.classList.add('bump'); }).observe(pr, { childList: true, characterData: true, subtree: true });
  }
})();
