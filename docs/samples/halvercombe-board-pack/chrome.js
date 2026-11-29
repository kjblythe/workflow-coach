/* chrome.js: the reader's controls (chrome.css says where each one sits). Loaded after deck.js.
   Audience window only: the presenter view and print have their own furniture.
   window.DECK_THEME (set in slides.js) says whether the deck has two palettes and which is on. */
(function () {
  if (!window.deck || !window.deck.stage) return;
  const hash = location.hash, q = new URLSearchParams(location.search);
  const T = window.DECK_THEME || null;           // { key, theme, src(name, theme) } or null

  /* Every piece reloads in the new palette. One that was at rest lands at rest (the deck re-sends its
     step); one that was drawing carries on from the same moment, so a switch never jumps a slide to its end. */
  const clock = new Map(), resumeAt = new Map();
  addEventListener('message', (e) => {
    const d = e.data || {};
    if (d.type === 'piece:clock') clock.set(e.source, d.t);
    if (d.type === 'piece:playing' && !d.playing) clock.delete(e.source);
    if (d.type === 'piece:ready' && resumeAt.has(e.source)) { e.source.postMessage({ type: 'deck:resume', t: resumeAt.get(e.source) }, '*'); resumeAt.delete(e.source); }
  });
  function swapFrames(theme) {
    document.documentElement.dataset.theme = theme;
    document.querySelectorAll('iframe[data-src]').forEach((f) => {
      const src = T.src(f.dataset.piece, theme);
      f.dataset.src = src;
      if (!f.getAttribute('src')) return;
      f.classList.add('swapping');
      setTimeout(() => {
        const w = f.contentWindow;
        if (clock.has(w)) { resumeAt.set(w, clock.get(w)); clock.delete(w); }
        f.addEventListener('load', () => setTimeout(() => f.classList.remove('swapping'), 90), { once: true });
        f.src = src;
      }, 220);
    });
  }

  if (/^#(print|presenter)/.test(hash) || q.has('print') || q.get('view') === 'presenter') return;

  /* A README sample, not a talk: no full screen and no presenter view (F and P do nothing). */
  addEventListener('keydown', (e) => {
    if (!e.metaKey && !e.ctrlKey && !e.altKey && /^[fFpP]$/.test(e.key)) e.stopImmediatePropagation();
  }, true);

  const N = window.DECK.slides.length;
  const pad = (n) => String(n).padStart(2, '0');
  const svg = (d, extra = '') => `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" ${extra}>${d}</svg>`;
  const I = {
    prev: '<path d="M15 5l-7 7 7 7"/>',
    next: '<path d="M9 5l7 7-7 7"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    moon: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9z"/>',
  };
  const small = (d, cls, fill) => `<svg class="${cls}" width="15" height="15" viewBox="0 0 24 24" fill="${fill ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;

  const el = document.createElement('div');
  el.className = 'chrome';
  el.innerHTML = `
    ${T ? `<div class="ch-theme" role="group" aria-label="Palette">
      <button type="button" data-theme="light" aria-label="Light palette" title="Light">${svg(I.sun)}</button>
      <button type="button" data-theme="dark" aria-label="Dark palette" title="Dark">${svg(I.moon)}</button>
    </div>` : ''}
    <div class="ch-progress" aria-hidden="true"><span class="ch-marks">${'<i></i>'.repeat(N)}</span><span class="ch-counter"></span></div>
    <div class="ch-nav">
      <button type="button" class="ch-replay" data-s="wait">
      <span class="g">${small('<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>', 's-replay')}${small('<path d="M5 6l6 6-6 6"/><path d="M12 6l6 6-6 6"/><path d="M20 6v12"/>', 's-skip')}</span>
      <span class="w"><span class="s-replay">Replay</span><span class="s-skip">Skip</span></span>
    </button>
      <span class="ch-sep"></span>
      <button type="button" class="ch-btn ch-prev" aria-label="Previous slide" title="Back (←)">${svg(I.prev)}</button>
      <button type="button" class="ch-btn ch-next" aria-label="Next slide" title="Next (→)">${svg(I.next)}</button>
    </div>`;
  deck.stage.inner.appendChild(el);

  const $ = (s) => el.querySelector(s);
  const replay = $('.ch-replay'), counter = $('.ch-counter'), marks = [...el.querySelectorAll('.ch-marks i')];
  const prevB = $('.ch-prev'), nextB = $('.ch-next');
  const act = (fn) => (e) => { e.stopPropagation(); fn(); e.currentTarget.blur(); };

  prevB.addEventListener('click', act(() => deck.prev()));
  nextB.addEventListener('click', act(() => deck.next()));
  replay.addEventListener('click', act(() => {
    const s = deck.state;
    if (replay.dataset.s === 'replay') deck.go(s.i + 1, s.b, 'play');
    else if (replay.dataset.s === 'skip') deck.next();                      // finishes the drawing
  }));

  /* The slide on screen plays by itself once its piece has loaded, as the CV's slides do on arrival. */
  let started = false;
  addEventListener('message', (e) => {
    if (started || (e.data || {}).type !== 'piece:ready') return;
    const f = document.querySelectorAll('.slide')[deck.state.i]?.querySelector('iframe');
    if (!f || f.contentWindow !== e.source) return;
    started = true;
    setTimeout(() => { const s = deck.state; if (s.mode === 'start') deck.next(); else deck.go(s.i + 1, s.b, 'play'); }, 250);
  });
  /* Space or Enter on a focused control presses that control; it must not also reach the deck's keys */
  el.addEventListener('keydown', (e) => { if ((e.key === ' ' || e.key === 'Enter') && e.target.closest('button')) e.stopPropagation(); });

  /* A small screen (a phone, a narrow window): the slide is too small to carry controls at a size a
     finger can press, so they move out of the slide into a bar of their own, at full size, under it. */
  function place() {
    const r = deck.stage.inner.getBoundingClientRect();
    const out = r.width < 960;
    document.body.classList.toggle('ch-out', out);
    if (out) {
      if (el.parentNode !== document.body) document.body.appendChild(el);
      const room = innerHeight - r.bottom;
      el.style.top = (room >= 76 ? Math.round(r.bottom + 16) : innerHeight - 60) + 'px';
    } else if (el.parentNode !== deck.stage.inner) {
      deck.stage.inner.appendChild(el);
      el.style.top = '';
    }
  }
  addEventListener('resize', place);
  requestAnimationFrame(place);

  function tick() {
    const s = deck.state, will = deck.pressWill();
    replay.dataset.s = s.mode === 'start' ? 'wait' : will === 'finish' ? 'skip' : 'replay';
    counter.textContent = `${pad(s.i + 1)} / ${pad(N)}`;
    marks.forEach((m, k) => { m.className = k < s.i ? 'past' : k === s.i ? 'now' : ''; });
    prevB.disabled = s.i === 0 && s.mode !== 'play';
    nextB.disabled = s.i === N - 1 && will === 'next';
  }
  setInterval(tick, 120); tick();

  /* ---- the palette ---- */
  if (!T) return;
  const buttons = [...el.querySelectorAll('.ch-theme button')];
  function paint(theme) {
    document.documentElement.dataset.theme = theme;
    buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.theme === theme)));
  }
  function setTheme(theme, { store = true } = {}) {
    if (theme === T.theme) return;
    T.theme = theme;
    paint(theme);
    if (store) { try { localStorage.setItem(T.key, theme); } catch (e) { /* storage refused */ } }
    swapFrames(theme);
  }
  paint(T.theme);
  buttons.forEach((b) => b.addEventListener('click', act(() => setTheme(b.dataset.theme))));
  /* another tab changed it */
  addEventListener('storage', (e) => { if (e.key === T.key && e.newValue) setTheme(e.newValue, { store: false }); });
})();
