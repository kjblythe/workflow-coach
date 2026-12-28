/* checks.js: the deck's quick checks, run in a real browser against slides.js.

   beats   every slide has a unique id and at least one beat; nothing on a slide (a data-beat
           element, a build-up list's last item, a change in place under .at-k in its css, a video's
           data-play-at, the print beat, a live piece's steps) asks for a beat the slide doesn't
           have; every data-in names an entrance, every draw has a shape to draw, every data-count
           holds one number, written so it reads only one way (1,234.5)
   notes   every beat has a speaker note (or every slide, when DECK.notes is 'slide')
   timing  the notes, spoken, fit the planned length (DECK.minutes): not over, not well short
   offline (run.py) nothing is fetched from outside the deck's folder
   print   (run.py) the print view prints to a PDF with exactly one page per slide; the page
           lists the slide count (SLIDES: n) for it

   Each check prints PASS or FAIL with the reason. run.py --prove plants a fault for each one and
   confirms it fails. Add a check here when the plan's quality bar names one, and a fault for it in
   run.py. */
(function () {
  'use strict';
  const lines = [];
  const failed = new Set();
  const pass = (check, msg) => lines.push(`PASS ${check}: ${msg}`);
  const fail = (check, msg) => { failed.add(check); lines.push(`FAIL ${check}: ${msg}`); };

  const D = window.DECK;
  const slides = (D && Array.isArray(D.slides)) ? D.slides : null;

  function finish() {
    const result = failed.size ? `RESULT: FAIL (${[...failed].join(', ')})` : 'RESULT: PASS';
    const pre = document.getElementById('result');
    pre.innerHTML = '';
    ['==CHECKS==', ...lines, result, 'SLIDES: ' + (slides ? slides.length : '?'), '==END=='].forEach((l) => {
      const span = document.createElement('div');
      span.textContent = l;
      if (l.startsWith('FAIL') || l.startsWith('RESULT: FAIL')) span.className = 'fail';
      if (l.startsWith('PASS') || l === 'RESULT: PASS') span.className = 'pass';
      pre.appendChild(span);
    });
    document.title = result;
  }

  if (!slides || !slides.length) {
    fail('beats', 'slides.js did not define window.DECK with a slides list (is there a syntax error?)');
    finish();
    return;
  }

  const beatsOf = (s) => Array.isArray(s.beats) ? s.beats.length : 0;
  const ENTRANCES = ['rise', 'fade', 'reveal', 'reveal-up', 'scale', 'draw', 'none'];
  const SHAPES = 'path, line, polyline, polygon, circle, ellipse, rect';
  /* the one number a count can run to: deck.js reads it the same way (readCount), so keep them in step */
  function countProblem(text) {
    const found = text.match(/\d(?:[\d.,'’\s]*\d)?/g) || [];
    if (!found.length) return 'holds no number to count to';
    if (found.length > 1) return `holds more than one number (${found.join(' and ')}); put data-count on the one that counts, in an element of its own`;
    const n = found[0];
    if (/^[1-9]\d{0,2}\.\d{3}$/.test(n)) return `reads two ways (${n} is a decimal in some countries and thousands in others); write thousands with a comma, or a decimal to another number of places`;
    if (/[¼-¾⅐-⅟↉]/.test(text) || /[.,]/.test(text[text.indexOf(n) - 1] || '') || !/^(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?$/.test(n)) return 'is not written the way a count reads it, so it would run through wrong figures: 1,234.5 is (commas between thousands, a point before decimals). Write it so, or drop data-count and it arrives whole';
    return '';
  }
  const name = (s, i) => `slide ${i + 1}${s.id ? ' (' + s.id + ')' : ''}`;

  /* ---- beats ---- */
  const before = failed.size;
  const seen = {};
  slides.forEach((s, i) => {
    if (!s.id) fail('beats', `${name(s, i)} has no id`);
    else if (seen[s.id] !== undefined) fail('beats', `${name(s, i)} has the same id as slide ${seen[s.id] + 1}`);
    else seen[s.id] = i;
    const n = beatsOf(s);
    if (n < 1) { fail('beats', `${name(s, i)} has no beats; give it at least one`); return; }
    const t = document.createElement('template');
    t.innerHTML = s.html || '';
    t.content.querySelectorAll('[data-beat]').forEach((el) => {
      const k = Number(el.getAttribute('data-beat'));
      if (!Number.isInteger(k) || k < 1) fail('beats', `${name(s, i)}: data-beat="${el.getAttribute('data-beat')}" is not a beat number`);
      else if (k > n) fail('beats', `${name(s, i)}: an element appears at beat ${k}, but the slide has ${n} beat${n > 1 ? 's' : ''}`);
    });
    /* the motion building blocks (README, "Motion") */
    t.content.querySelectorAll('[data-in]').forEach((el) => {
      const kind = el.getAttribute('data-in');
      if (!ENTRANCES.includes(kind)) fail('beats', `${name(s, i)}: data-in="${kind}" is not an entrance (${ENTRANCES.join(', ')})`);
      else if (kind === 'draw' && !el.hasAttribute('data-stagger') && !el.hasAttribute('data-build') &&
        !el.matches(SHAPES) && !el.querySelector(SHAPES)) fail('beats', `${name(s, i)}: data-in="draw" is on an element with no SVG shape to draw`);
    });
    t.content.querySelectorAll('[data-build]').forEach((el) => {
      const v = el.getAttribute('data-build');
      const start = v === '' ? 1 : Number(v);
      if (!Number.isInteger(start) || start < 1) { fail('beats', `${name(s, i)}: data-build="${v}" is not a beat number`); return; }
      const items = el.children.length;
      const last = Math.max(0, ...[...el.children].map((c, k) => c.hasAttribute('data-beat') ? Number(c.getAttribute('data-beat')) : start + k));
      if (!items) fail('beats', `${name(s, i)}: a build-up list (data-build) has no items`);
      else if (last > n) fail('beats', `${name(s, i)}: a build-up list of ${items} item${items > 1 ? 's' : ''} from beat ${start} needs beat ${last}, but the slide has ${n} beat${n > 1 ? 's' : ''}`);
    });
    t.content.querySelectorAll('[data-count]').forEach((el) => {
      const text = el.textContent.trim(), wrong = countProblem(text);
      if (wrong) fail('beats', `${name(s, i)}: data-count is on "${text}", which ${wrong}`);
      const from = el.getAttribute('data-count').trim();
      if (from !== '' && (countProblem(from) || !/^-?\d(?:[\d,.]*\d)?$/.test(from))) fail('beats', `${name(s, i)}: data-count="${from}" is not a number to count from, written as 1,234.5 is`);
    });
    for (const m of String(s.css || '').matchAll(/\.at-(\d+)\b/g)) {
      if (Number(m[1]) > n) fail('beats', `${name(s, i)}: its css changes something at beat ${m[1]} (.at-${m[1]}), but the slide has ${n} beat${n > 1 ? 's' : ''}`);
    }
    t.content.querySelectorAll('video[data-play-at]').forEach((el) => {
      const k = Number(el.getAttribute('data-play-at'));
      if (!Number.isInteger(k) || k < 1 || k > n) fail('beats', `${name(s, i)}: a video plays at beat ${el.getAttribute('data-play-at')}, but the slide has beats 1 to ${n}`);
    });
    if (s.printBeat !== undefined && !(Number.isInteger(s.printBeat) && s.printBeat >= 1 && s.printBeat <= n)) {
      fail('beats', `${name(s, i)}: printBeat ${s.printBeat} is outside beats 1 to ${n}`);
    }
    if (s.piece) {
      if (!t.content.querySelector('[data-piece]')) fail('beats', `${name(s, i)} has a piece but no <div data-piece></div> to hold it`);
      if (!s.piece.src) fail('beats', `${name(s, i)}: its piece has no src`);
      if (s.piece.steps > n) fail('beats', `${name(s, i)}: its piece takes ${s.piece.steps} steps, but the slide has ${n} beats`);
    }
  });

  /* live pieces must load and report their steps */
  const pieces = slides.map((s, i) => ({ s, i })).filter((x) => x.s.piece && x.s.piece.src);
  const reported = new Map();
  addEventListener('message', (e) => {
    const d = e.data || {};
    if (d.type !== 'piece:ready') return;
    const f = [...document.querySelectorAll('#frames iframe')].find((x) => x.contentWindow === e.source);
    if (f) reported.set(Number(f.dataset.i), d.steps);
  });
  pieces.forEach(({ s, i }) => {
    const f = document.createElement('iframe');
    f.dataset.i = i;
    f.src = new URL(s.piece.src, new URL('../', location.href)).href;   // from the deck's folder; a full address as it is
    document.getElementById('frames').appendChild(f);
  });

  const started = Date.now();
  (function wait() {
    if (reported.size < pieces.length && Date.now() - started < 3000) { setTimeout(wait, 50); return; }
    pieces.forEach(({ s, i }) => {
      if (!reported.has(i)) { fail('beats', `${name(s, i)}: its piece ${s.piece.src} did not load or never sent piece:ready`); return; }
      const steps = reported.get(i), n = beatsOf(s);
      if (steps > n) fail('beats', `${name(s, i)}: its piece reports ${steps} steps, but the slide has ${n} beats`);
      if (s.piece.steps !== undefined && steps !== s.piece.steps) fail('beats', `${name(s, i)}: slides.js says the piece takes ${s.piece.steps} steps; the piece reports ${steps}`);
    });
    if (failed.size === before) {
      pass('beats', `${slides.length} slides, ${slides.reduce((a, s) => a + beatsOf(s), 0)} beats, ${pieces.length} live piece${pieces.length === 1 ? '' : 's'}; nothing asks for a beat its slide doesn't have`);
    }

    /* ---- notes ---- */
    const perSlide = D.notes === 'slide';
    const missing = [];
    slides.forEach((s, i) => {
      if (perSlide) { if (!String(s.note || '').trim()) missing.push(name(s, i)); return; }
      (s.beats || []).forEach((b, k) => {
        if (!String((b && b.note) || '').trim()) missing.push(`${name(s, i)} beat ${k + 1}`);
      });
    });
    if (missing.length) fail('notes', `no note on ${missing.join('; ')}`);
    else pass('notes', perSlide ? `every slide has a note (${slides.length})` : `every beat has a note (${slides.reduce((a, s) => a + beatsOf(s), 0)})`);

    /* ---- timing ----
       Spoken notes at 160 words a minute (quick) to 120 (careful), plus 2 s for each press and 30 s
       for each slide with a live piece to drive. Fails when even the quick pace runs over, or when
       even the careful pace falls short of 85% of the planned length. */
    const words = slides.reduce((a, s) => a + (perSlide ? [s.note] : (s.beats || []).map((b) => b && b.note))
      .join(' ').split(/\s+/).filter(Boolean).length, 0);
    const extra = slides.reduce((a, s) => a + 2 * beatsOf(s) + (s.piece ? 30 : 0), 0) / 60;
    const lo = words / 160 + extra, hi = words / 120 + extra;
    const range = `${lo.toFixed(1)} to ${hi.toFixed(1)} min from ${words} words of notes`;
    if (!D.minutes) pass('timing', `${range}; no planned length set (DECK.minutes)`);
    else if (lo > D.minutes) fail('timing', `${range}, over the planned ${D.minutes} min even at a quick pace; cut a beat or a slide`);
    else if (hi < 0.85 * D.minutes) fail('timing', `${range}, short of the planned ${D.minutes} min even at a careful pace; fill out the notes or plan a shorter talk`);
    else pass('timing', `${range}, against ${D.minutes} min planned${hi > D.minutes ? ' (a careful pace runs over)' : ''}`);

    finish();
  })();
})();
