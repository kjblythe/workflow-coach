/* craft.js: the deck's craft warnings, measured on the deck itself in a real browser (craft.html).

   It plays every beat of every slide, the way a press plays it, and reads what moves from the
   browser's own list of animations. It counts meanings, not pixels: a slide of 300 dots with one lit
   subset is one visual, not 300 things, so nothing here counts marks or colours.

   captions  a sentence arrives after the slide's first marks have started moving: a caption
             narrating the motion. A sentence is five or more words ending in . ! or ?, or twelve or
             more words however it ends. A short label arriving with its own mark is not one, and
             nothing inside .source (a source line) ever is. A mark is anything that moves and holds
             no words: a shape, a bar, a block
   loops     something on a slide never stops moving: motion lands, then rests
   scale     (a FAIL, not a warning) a mark with data-value is drawn longer or shorter than its number
             on its chart's scale, or sits outside any data-scale (README, Drawn to scale)
   overflow  (a FAIL, not a warning) words on a slide run past its edge, where they are cut off. Held on
             every beat, at rest, for the words that beat shows. Words cut by a box of their own inside the
             slide (a label ending in an ellipsis, a list in a frame) are that box's, not the slide's, and
             words parked wholly off the slide on one beat are fine when another beat brings them on.
             data-bleed on an element says its words are meant to run off. A picture or a shape may cross
             the edge: only words are held
   A live piece or a video moves inside itself, out of this page's sight, so it reports itself
   (README, "A live piece"). A piece's piece:ready message carries motion (ms per step, from the press
   until it rests; Infinity, or loops: true, when something never stops) and words (each line that
   arrives after its marks start moving: { step, at, text }); a video loops by its loop attribute, and
   its data-words attribute lists its words the same way. Those count with the slide's own. Whatever a
   piece or video doesn't report stays not measured: a NOTE line, never a PASS.

   Nothing here limits a slide's words or how long its motion runs: those are judgement, not defects.
   The MEASURED line, shown in craft.html, gives each slide's motion time as information only.

   craft.html?film=3.2 measures nothing: it plays slide 3's beat 2 for run.py --film to shoot.

   These are warnings: they print WARN and never fail the run. A deck can break one on purpose when
   its owner says so (their answer logged). run.py --prove plants a fault for each one. */
(function () {
  'use strict';
  const out = [];
  const say = (l) => out.push(l);

  const words = (text) => String(text || '').split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w));
  const isSentence = (text) => {
    const w = words(text);
    return (w.length >= 5 && /[.!?]["'”’)]*$/.test(String(text).trim())) || w.length >= 12;
  };
  /* what each live piece and video says about itself: the deck can't see inside them */
  const reports = new Map();       // a piece's window -> its piece:ready message
  addEventListener('message', (e) => {
    const d = e.data || {};
    if (d.type === 'piece:ready' && e.source) reports.set(e.source, d);
  });
  /* a video whose <source> failed sets no error of its own: its source says so (errors don't bubble) */
  const noSource = new Set();
  document.addEventListener('error', (e) => {
    if (e.target && e.target.tagName === 'SOURCE' && e.target.parentElement) noSource.add(e.target.parentElement);
  }, true);
  const isMs = (x) => typeof x === 'number' && x >= 0 && !Number.isNaN(x);
  /* a list of { step, at, text } (a video's leaves out step), or null when it is missing or unreadable */
  function wordList(list, video) {
    if (!Array.isArray(list)) return null;
    const ok = list.every((w) => w && typeof w.text === 'string' && isMs(w.at) && isFinite(w.at)
      && (video || (Number.isInteger(w.step) && w.step >= 1)));
    return ok ? list : null;
  }
  const VIDEOS = 'video[data-play-at], video[autoplay], video[controls]';
  /* what a slide's live pieces and videos add to beat b (1-based): { motion, loops, words, unmeasured } */
  function inner(sec, s, b) {
    const add = { motion: 0, loops: false, words: [], loopsUnknown: [], wordsUnknown: [] };
    sec.querySelectorAll('iframe[data-src]').forEach((f) => {
      const d = reports.get(f.contentWindow);
      const what = 'a live piece (' + f.dataset.src.slice(0, 40) + ')';
      if (!d) { add.loopsUnknown.push(what + ' that never said it was ready'); add.wordsUnknown.push(what + ' that never said it was ready'); return; }
      let m = d.motion;
      if (isMs(m) && (d.steps === 1 || d.steps === undefined)) m = [m];
      const readable = Array.isArray(m) && m.every(isMs);
      if (d.loops === true || (readable && m.some((x) => x === Infinity))) add.loops = true;
      else if (readable) add.motion = Math.max(add.motion, m[b - 1] || 0);
      /* whether it loops is known from loops: true or false, or from a motion report that can be read */
      if (d.loops !== true && d.loops !== false && !readable) {
        add.loopsUnknown.push(what + (m === undefined ? ' that reports neither its motion nor whether it loops' : ' whose motion report can\'t be read'));
      }
      const w = wordList(d.words, false);
      if (w) w.filter((x) => x.step === b).forEach((x) => add.words.push(x));
      else add.wordsUnknown.push(what + (d.words === undefined ? ' that reports no words' : ' whose words report can\'t be read'));
    });
    sec.querySelectorAll(VIDEOS).forEach((v) => {
      const k = +v.dataset.playAt || 1;
      const where = v.getAttribute('src') || (v.querySelector('source[src]') || { getAttribute: () => 'no src' }).getAttribute('src');
      const what = 'a video (' + where.slice(0, 40) + ')';
      const byHand = !v.hasAttribute('data-play-at') && !v.autoplay;   // its controls play it, at no beat
      if (v.loop && (byHand ? b === 1 : k === b)) add.loops = true;
      else if (!byHand && k === b && isFinite(v.duration) && v.duration >= 0) add.motion = Math.max(add.motion, v.duration * 1000);
      if (b !== 1) return;          // a video's words are judged once, with its own beat
      let w = null;
      try { w = wordList(JSON.parse(v.dataset.words), true); } catch (e) { w = null; }
      if (w) add.words.push(...w.map((x) => ({ step: k, at: x.at, text: x.text })));
      else add.wordsUnknown.push(what + (v.dataset.words === undefined ? ' with no data-words' : ' whose data-words can\'t be read'));
    });
    return add;
  }

  /* drawn to scale: each mark that shows a number by its length carries data-value, and the marks of
     one chart sit inside one data-scale element. At the slide's last beat, at rest, each mark's drawn
     length is held against its number on its own chart's scale (the middle of its marks' lengths per
     unit), so one bar squeezed by its row or sized by hand stands out. The length is the side named by
     data-scale ("width" or "height"), or the side that varies most across the chart's marks. */
  const SCALE_TOL = 0.03, SCALE_PX = 2;   // a mark may be off by 3% or 2 px (rounding), whichever is more
  const num = (x) => (Math.round(x * 100) / 100).toLocaleString('en-GB');
  function drawnToScale(sec) {
    const res = { marks: 0, compared: 0, charts: 0, wrong: [], loose: 0 };
    const zoom = sec.getBoundingClientRect().width / (sec.offsetWidth || 1) || 1;
    const groups = new Map();
    sec.querySelectorAll('[data-value]').forEach((el) => {
      res.marks++;
      const g = el.parentElement && el.parentElement.closest('[data-scale]');
      const raw = el.getAttribute('data-value');
      const v = Math.abs(Number(String(raw).replace(/[,\s£$€%]/g, '')));   // a loss is drawn as long as a gain
      if (!g || !sec.contains(g)) { res.loose++; return; }
      if (raw === '' || !Number.isFinite(v) || v < 0) { res.wrong.push(`data-value="${raw}" is not a number`); return; }
      if (!groups.has(g)) groups.set(g, []);
      groups.get(g).push({ el, v });
    });
    groups.forEach((marks, g) => {
      const holder = g.closest('[aria-label]');     // the slide's own label names the slide, not the chart
      const named = holder && holder !== sec ? holder.getAttribute('aria-label') : '';
      const chart = named ? `the chart "${named.trim().slice(0, 40)}${named.trim().length > 40 ? '…' : ''}"` : 'a chart';
      const rects = marks.map((m) => m.el.getBoundingClientRect());
      let side = g.getAttribute('data-scale');
      if (side !== 'width' && side !== 'height') {
        const spread = (k) => Math.max(...rects.map((r) => r[k])) - Math.min(...rects.map((r) => r[k]));
        side = spread('height') > spread('width') ? 'height' : 'width';
      }
      const len = rects.map((r) => r[side] / zoom);
      const per = marks.map((m, j) => (m.v > 0 ? len[j] / m.v : null)).filter((x) => x !== null).sort((a, b) => a - b);
      if (marks.length < 2 || !per.length) return;   // one mark alone has nothing to be held against
      res.charts++;
      res.compared += marks.length;
      const k = per.length % 2 ? per[(per.length - 1) / 2] : (per[per.length / 2 - 1] + per[per.length / 2]) / 2;
      const off = [];
      marks.forEach((m, j) => {
        const want = m.v * k;
        if (Math.abs(len[j] - want) > Math.max(SCALE_PX, SCALE_TOL * want)) {
          off.push(`${num(m.v)} is drawn ${Math.round(len[j])} px ${side === 'width' ? 'long' : 'tall'}, where the chart's scale puts it at ${Math.round(want)} px`);
        }
      });
      /* a larger number drawn shorter than a smaller one, said plainly */
      const flipped = [];
      marks.forEach((a, x) => marks.forEach((b, y) => {
        if (a.v > b.v && len[x] + SCALE_PX < len[y]) flipped.push(`${num(a.v)} is drawn shorter than ${num(b.v)}`);
      }));
      if (off.length) res.wrong.push(`in ${chart}, ${[...flipped.slice(0, 1), ...off.slice(0, 3)].join('; ')}${off.length > 3 ? ` (and ${off.length - 3} more)` : ''}`);
    });
    return res;
  }

  /* words cut off by the slide's edge: every line of text a beat shows, at rest, against the slide's box.
     (A slide clips what runs past it, so nothing else on the page, nor in the PDF, says it is missing.) */
  const EDGE_PX = 2;
  const SEEN = { visibilityProperty: true, opacityProperty: true };
  const forReadersOnly = (el, sec) => {   // text drawn for a screen reader alone: a clipped box of a pixel or so
    for (let x = el; x && x !== sec; x = x.parentElement) if (x.offsetWidth <= 2 && x.offsetHeight <= 2 && getComputedStyle(x).overflow !== 'visible') return true;
    return false;
  };
  /* the boxes around an element, inside the slide, that clip what runs past them, as rectangles. One that
     clips at the slide's own edge or beyond is no frame of its own: words cut there are cut by the slide */
  function framesOf(el, sec) {
    const frames = [];
    let out = false;                       // past an absolute element: only its containing block and up clip it
    for (let x = el; x && x !== sec; x = x.parentElement) {
      const s = getComputedStyle(x);
      if (out && (s.position !== 'static' || s.transform !== 'none')) out = false;
      if (!out && s.display !== 'inline') {
        const r = x.getBoundingClientRect(), all = [-Infinity, Infinity];
        const [left, right] = s.overflowX === 'visible' ? all : [r.left, r.right], [top, bottom] = s.overflowY === 'visible' ? all : [r.top, r.bottom];
        if (s.overflowX !== 'visible' || s.overflowY !== 'visible') frames.push({ left, right, top, bottom });
      }
      if (s.position === 'absolute') out = true;
    }
    return frames;
  }
  function offTheSlide(sec, res) {
    const box = sec.getBoundingClientRect(), zoom = box.width / (sec.offsetWidth || 1) || 1;
    const walk = document.createTreeWalker(sec, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    for (let t = walk.nextNode(); t; t = walk.nextNode()) {
      const el = t.parentElement;
      if (!t.data.trim() || el.closest('[data-bleed], style, script, title, desc') || !el.checkVisibility(SEEN) || forReadersOnly(el, sec)) continue;
      res.read.add(t);
      if (res.cut.has(t)) continue;
      range.selectNodeContents(t);
      const over = { bottom: 0, right: 0, top: 0, left: 0 };
      const edge = EDGE_PX * zoom, frames = framesOf(el, sec);
      /* does a frame of the words' own, ending inside the slide on this side, clip them first? */
      const framed = (side) => frames.some((f) => (side === 'bottom' || side === 'right' ? f[side] < box[side] - edge : f[side] > box[side] + edge));
      let lines = 0, away = 0;             // the lines of these words, and those wholly off the slide
      for (const r of range.getClientRects()) {
        if (!r.width || !r.height) continue;
        lines++;
        if (r.top >= box.bottom - edge || r.left >= box.right - edge || r.bottom <= box.top + edge || r.right <= box.left + edge) away++;
        over.bottom = Math.max(over.bottom, r.bottom - box.bottom); over.right = Math.max(over.right, r.right - box.right);
        over.top = Math.max(over.top, box.top - r.top); over.left = Math.max(over.left, box.left - r.left);
      }
      for (const k in over) if (framed(k)) over[k] = 0;
      const side = Object.keys(over).reduce((a, k) => (over[k] > over[a] ? k : a));
      if (!lines) continue;
      if (over[side] <= edge) { res.on.add(t); continue; }
      const said = `"${t.data.trim().replace(/\s+/g, ' ').slice(0, 50)}" runs ${Math.ceil(over[side] / zoom)} px past the ${side} edge`;
      if (away === lines) res.away.set(t, said); else res.cut.set(t, said);
    }
  }

  function finish() {
    const pre = document.getElementById('result');
    pre.innerHTML = '';
    ['==CRAFT==', ...out, '==END=='].forEach((l) => {
      const d = document.createElement('div');
      d.textContent = l;
      d.className = l.startsWith('WARN') ? 'warn' : l.startsWith('FAIL') ? 'fail' : l.startsWith('PASS') ? 'pass' : '';
      pre.appendChild(d);
    });
    document.title = 'craft: done';
  }

  function measure() {
    const D = window.DECK, deck = window.deck;
    if (!D || !Array.isArray(D.slides) || !D.slides.length || !deck || !deck.stage) {
      say('FAIL craft: the deck did not load here (slides.js or deck.js stopped), so nothing was measured');
      return finish();
    }
    const stage = deck.stage;
    const name = (s, i) => `slide ${i + 1}${s.id ? ' (' + s.id + ')' : ''}`;
    const rows = [];

    D.slides.forEach((s, i) => {
      const n = Math.max(1, (s.beats || []).length);
      const sec = stage.sections[i];
      let clock = 0;               // the slide's own motion time so far, presses added up
      let firstMark = Infinity;    // when its first mark started moving, on that clock
      const captions = [];
      let loops = false;
      const loopsUnknown = new Set(), wordsUnknown = new Set();
      const videoWords = [];       // a video's words wait for its beat's place on the slide's clock
      for (let b = 1; b <= n; b++) {
        deck.go(i + 1, b, 'play');
        const anims = sec.getAnimations({ subtree: true });
        let beatEnd = 0;
        const starts = new Map();  // element -> when it starts moving in this beat
        anims.forEach((a) => {
          const t = a.effect && a.effect.getComputedTiming();
          if (!t) return;
          if (!isFinite(t.endTime)) { loops = true; return; }
          beatEnd = Math.max(beatEnd, t.endTime);
          const el = a.effect.target;
          if (!el || el === sec) return;
          const at = a.effect.getTiming().delay || 0;
          if (!starts.has(el) || starts.get(el) > at) starts.set(el, at);
        });
        const texts = [];
        starts.forEach((at, el) => {
          if (el.closest('.source')) return;
          if (!words(el.textContent).length) firstMark = Math.min(firstMark, clock + at);
          else texts.push([el, clock + at]);
        });
        texts.forEach(([el, at]) => {
          if (at > firstMark && isSentence(el.textContent)) {
            captions.push(`beat ${b}, "${(el.innerText || el.textContent).trim().replace(/\s+/g, ' ').slice(0, 60)}"`);
          }
        });
        /* the slide's live pieces and videos, from their own reports */
        const add = inner(sec, s, b);
        if (add.loops) loops = true;
        beatEnd = Math.max(beatEnd, add.motion);
        add.loopsUnknown.forEach((x) => loopsUnknown.add(x));
        add.wordsUnknown.forEach((x) => wordsUnknown.add(x));
        add.words.forEach((x) => (x.step === b ? (isSentence(x.text) && captions.push(`beat ${b}, "${x.text.trim().replace(/\s+/g, ' ').slice(0, 60)}"`)) : videoWords.push(x)));
        clock += beatEnd;
        anims.forEach((a) => { try { if (isFinite(a.effect.getComputedTiming().endTime)) a.finish(); } catch (e) { /* already gone */ } });
        stage.endMove();           // the move between slides ends on its own timer in the deck; end it now
      }
      deck.go(i + 1, n, 'rest');
      const scale = drawnToScale(sec);
      const edge = { read: new Set(), on: new Set(), away: new Map(), cut: new Map() };
      for (let b = 1; b <= n; b++) { deck.go(i + 1, b, 'rest'); offTheSlide(sec, edge); }
      edge.away.forEach((said, t) => { if (!edge.on.has(t) && !edge.cut.has(t)) edge.cut.set(t, said); });   // off on every beat that shows them
      /* a video's words on a beat other than its own: judged by the beat the video plays at */
      videoWords.forEach((x) => { if (isSentence(x.text)) captions.push(`beat ${x.step}, "${x.text.trim().replace(/\s+/g, ' ').slice(0, 60)}"`); });
      rows.push({ s, i, motion: Math.round(clock), loops, captions,
        loopsUnknown: [...loopsUnknown], wordsUnknown: [...wordsUnknown], scale, edge });
    });
    deck.go(1, 1, 'rest');

    /* ---- loops: a slide whose piece doesn't say whether it loops is not measured: it can warn, never pass ---- */
    const loopy = rows.filter((r) => r.loops);
    loopy.forEach((r) => say(`WARN loops: ${name(r.s, r.i)} has something that never stops moving; motion lands, then rests`));
    const known = rows.filter((r) => !r.loopsUnknown.length);
    if (!loopy.length && known.length) say(`PASS loops: nothing keeps moving once it lands${known.length < rows.length ? ` (${known.length} of ${rows.length} slides measured)` : ''}`);
    rows.filter((r) => r.loopsUnknown.length && !r.loops).forEach((r) => say(`NOTE loops: ${name(r.s, r.i)} is not measured: it has ${r.loopsUnknown.join(' and ')} (README, A live piece)`));

    /* ---- captions ---- */
    const told = rows.filter((r) => r.captions.length);
    told.forEach((r) => say(`WARN captions: ${name(r.s, r.i)} has ${r.captions.length} sentence${r.captions.length > 1 ? 's' : ''} arriving after its marks start moving, narrating the motion: ${r.captions.slice(0, 3).join('; ')}. Let the marks show it; keep the words to the claim and short labels`));
    const read = rows.filter((r) => !r.wordsUnknown.length);
    if (!told.length && read.length) say(`PASS captions: no sentence arrives after a slide's marks start moving${read.length < rows.length ? ` (${read.length} of ${rows.length} slides measured)` : ''}`);
    rows.filter((r) => r.wordsUnknown.length).forEach((r) => say(`NOTE captions: ${name(r.s, r.i)} is not measured: it has ${r.wordsUnknown.join(' and ')}, so its words inside aren't read (README, A live piece)`));

    /* ---- scale: a FAIL, not a warning: a bar that contradicts its own number misleads the reader ---- */
    rows.filter((r) => r.scale.loose).forEach((r) => say(`FAIL scale: ${name(r.s, r.i)} has ${r.scale.loose} mark${r.scale.loose > 1 ? 's' : ''} with data-value outside any data-scale, so ${r.scale.loose > 1 ? 'they have' : 'it has'} no chart to be measured against; put each chart's marks inside one element with data-scale (README, Drawn to scale)`));
    rows.filter((r) => r.scale.wrong.length).forEach((r) => say(`FAIL scale: ${name(r.s, r.i)}: ${r.scale.wrong.join('; ')}. Draw every mark on its chart's one scale, from zero, and keep its row from squeezing it`));
    const marked = rows.reduce((a, r) => a + r.scale.marks, 0);
    const compared = rows.reduce((a, r) => a + r.scale.compared, 0);
    if (!rows.some((r) => r.scale.loose || r.scale.wrong.length)) {
      const charts = rows.reduce((a, r) => a + r.scale.charts, 0);
      if (compared) say(`PASS scale: ${compared} marks in ${charts} chart${charts > 1 ? 's' : ''} are drawn to their numbers${marked > compared ? ` (${marked - compared} alone on a scale, with nothing to hold them against)` : ''}`);
      else say(marked
        ? `NOTE scale: ${marked} mark${marked > 1 ? 's carry' : ' carries'} data-value, but none shares a chart with another, so no drawn length was held against its number (README, Drawn to scale)`
        : 'NOTE scale: no mark carries data-value, so no drawn length was held against its number; give one to each bar, column or block whose length shows a number (README, Drawn to scale)');
    }

    /* ---- overflow: a FAIL: words the room and the PDF never see ---- */
    const cut = rows.filter((r) => r.edge.cut.size), lines = rows.reduce((a, r) => a + r.edge.read.size, 0);
    cut.forEach((r) => { const c = [...r.edge.cut.values()]; say(`FAIL overflow: ${name(r.s, r.i)}: ${c.slice(0, 3).join('; ')}${c.length > 3 ? ` (and ${c.length - 3} more)` : ''}, where the slide cuts it off. Cut words or make room; put data-bleed on words meant to run off (README, Checks)`); });
    if (!cut.length) say(lines ? `PASS overflow: no words run off a slide (${lines} pieces of text held against their slide's edges, on every beat)`
      : 'NOTE overflow: the slides hold no words of their own, so none were held against a slide\'s edges');

    /* information only, never judged: each slide's motion, its presses added up, and its captions */
    say('MEASURED: ' + rows.map((r) => `${r.i + 1}=${r.motion}ms${r.loops ? '+loop' : ''}/${r.wordsUnknown.length ? '?' : ''}${r.captions.length}c`).join(' '));
    finish();
  }

  /* craft.html?film=3.2: no measuring; play slide 3's beat 2 as a press would, from the frame before
     it, for run.py --film to shoot at moments after the press */
  function filmBeat(place) {
    const [i, b] = place.split('.').map((x) => Math.max(1, parseInt(x, 10) || 1));
    document.getElementById('result').remove();
    const D = window.DECK;
    const n = D.slides[i - 1] ? Math.max(1, (D.slides[i - 1].beats || []).length) : 0;
    if (!n || b > n) {
      document.body.innerHTML = `<p style="font: 40px system-ui; padding: 80px">No slide ${i} beat ${b} in this deck (${D.slides.length} slides).</p>`;
      return;
    }
    if (b > 1) window.deck.go(i, b - 1, 'rest');
    else if (i > 1) window.deck.go(i - 1, Math.max(1, (D.slides[i - 2].beats || []).length), 'rest');
    window.deck.go(i, b, 'play');
  }
  const FILM = new URLSearchParams(location.search).get('film');

  /* every live piece loads and every video reads its length before anything is measured; one that
     hasn't by then stays not measured */
  function whenInnerReady(then) {
    const stage = window.deck && window.deck.stage;
    if (!stage) return then();
    stage.sections.forEach((sec, k) => stage.loadPieces(k));
    const frames = [...document.querySelectorAll('iframe[data-src]')];
    const videos = [...document.querySelectorAll(VIDEOS)];
    videos.forEach((v) => { v.preload = 'metadata'; });
    const started = Date.now();
    (function check() {
      const waiting = document.fonts.status === 'loading' || frames.some((f) => !reports.has(f.contentWindow)) || videos.some((v) => v.readyState < 1 && !v.error && !noSource.has(v));
      if (waiting && Date.now() - started < 4000) { setTimeout(check, 50); return; }
      then();
    })();
  }

  /* run.py reads the browser's record of what the deck asked the network for while it played here. This one
     request, to an address that can't exist, proves that record works; only run.py asks for it */
  if (new URLSearchParams(location.search).has('record')) fetch('http://deck-offline-check.invalid/').catch(() => {});

  (function wait(tries) {
    if (window.__deckReady && FILM) { filmBeat(FILM); return; }
    if (window.__deckReady) {
      whenInnerReady(() => {
        try { measure(); } catch (e) { say('FAIL craft: measuring stopped with an error: ' + e.message); finish(); }
      });
      return;
    }
    if (tries > 200) { say('FAIL craft: the deck never said it was ready (deck.js did not finish loading)'); finish(); return; }
    setTimeout(() => wait(tries + 1), 25);
  })(0);
})();
