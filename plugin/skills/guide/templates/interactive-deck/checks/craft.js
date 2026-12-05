/* craft.js: the deck's craft warnings, measured on the deck itself in a real browser (craft.html).

   It plays every beat of every slide, the way a press plays it, and reads what moves from the
   browser's own list of animations; then it shows each slide at its print beat and counts its words.
   It counts meanings, not pixels: a slide of 300 dots with one lit subset is one visual, not 300
   things, so nothing here counts marks or colours.

   words     a slide carries more than WORDS words at its print beat (every visible word: headline,
             labels, numbers, source lines, and the words its live pieces and videos report)
   motion    a slide's motion, every press added up (each press: from the press to the last thing
             settling, the move between slides included), runs past MOTION_MS; or something loops
   captions  a sentence arrives after the slide's first marks have started moving: a caption
             narrating the motion. A sentence is five or more words ending in . ! or ?, or twelve or
             more words however it ends. A short label arriving with its own mark is not one, and
             nothing inside .source (a source line) ever is. A mark is anything that moves and holds
             no words: a shape, a bar, a block
   order     a line of five or more words in a picture's own panel is on screen before that picture
             arrives on a later press: the words that interpret the evidence come ahead of it
   scale     (a FAIL, not a warning) a mark with data-value is drawn longer or shorter than its number
             on its chart's scale, or sits outside any data-scale (README, Drawn to scale)
   A live piece or a video moves inside itself, out of this page's sight, so it reports itself
   (README, "A live piece"). A piece's piece:ready message carries motion (ms per step, from the press
   until it rests), words (each line that arrives after its marks start moving: { step, at, text }) and
   printWords (how many words it shows at its print step); a video's length is read from the file, its
   data-words attribute lists its words the same way, and data-print-words counts its last frame's.
   Those count with the slide's own. Whatever a piece or video doesn't report stays not measured: a
   NOTE line, never a PASS.

   craft.html?film=3.2 measures nothing: it plays slide 3's beat 2 for run.py --film to shoot.

   These are warnings: they print WARN and never fail the run. A deck can break one on purpose when
   its owner says so (their answer logged); most of the time a warning means something to cut.
   run.py --prove plants a fault for each one. The thresholds pass the densest slide the plugin's owner approved (a summary of four
   small counted visuals: 124 words, 5.6 s of motion, no captions). */
(function () {
  'use strict';
  const WORDS = 130;
  const MOTION_MS = 6000;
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
    const add = { motion: 0, loops: false, words: [], motionUnknown: [], wordsUnknown: [] };
    sec.querySelectorAll('iframe[data-src]').forEach((f) => {
      const d = reports.get(f.contentWindow);
      const what = 'a live piece (' + f.dataset.src.slice(0, 40) + ')';
      if (!d) { add.motionUnknown.push(what + ' that never said it was ready'); add.wordsUnknown.push(what + ' that never said it was ready'); return; }
      let m = d.motion;
      if (isMs(m) && (d.steps === 1 || d.steps === undefined)) m = [m];
      if (d.loops === true || (Array.isArray(m) && m.some((x) => x === Infinity))) add.loops = true;
      else if (Array.isArray(m) && m.every(isMs)) add.motion = Math.max(add.motion, m[b - 1] || 0);
      else add.motionUnknown.push(what + (m === undefined ? ' that reports no motion length' : ' whose motion report can\'t be read'));
      const w = wordList(d.words, false);
      if (w) w.filter((x) => x.step === b).forEach((x) => add.words.push(x));
      else add.wordsUnknown.push(what + (d.words === undefined ? ' that reports no words' : ' whose words report can\'t be read'));
    });
    sec.querySelectorAll(VIDEOS).forEach((v) => {
      const k = +v.dataset.playAt || 1;
      const where = v.getAttribute('src') || (v.querySelector('source[src]') || { getAttribute: () => 'no src' }).getAttribute('src');
      const what = 'a video (' + where.slice(0, 40) + ')';
      const byHand = !v.hasAttribute('data-play-at') && !v.autoplay;   // its controls play it, at no beat
      if (byHand && b === 1) add.motionUnknown.push(what + ' played by hand');
      else if (!byHand && k === b) {
        if (v.loop) add.loops = true;
        else if (isFinite(v.duration) && v.duration >= 0) add.motion = Math.max(add.motion, v.duration * 1000);
        else add.motionUnknown.push(what + ' whose length couldn\'t be read');
      }
      if (b !== 1) return;          // a video's words are judged once, with its own beat
      let w = null;
      try { w = wordList(JSON.parse(v.dataset.words), true); } catch (e) { w = null; }
      if (w) add.words.push(...w.map((x) => ({ step: k, at: x.at, text: x.text })));
      else add.wordsUnknown.push(what + (v.dataset.words === undefined ? ' with no data-words' : ' whose data-words can\'t be read'));
    });
    return add;
  }

  /* the words a slide's live pieces and videos show at its print beat, from their own reports:
     { count, unknown } (what reported nothing, or something that can't be read) */
  const isCount = (x) => Number.isInteger(x) && x >= 0;
  function innerWords(sec) {
    const out = { count: 0, unknown: [] };
    sec.querySelectorAll('iframe[data-src]').forEach((f) => {
      const d = reports.get(f.contentWindow);
      const what = 'a live piece (' + f.dataset.src.slice(0, 40) + ')';
      if (!d) out.unknown.push(what + ' that never said it was ready');
      else if (isCount(d.printWords)) out.count += d.printWords;
      else out.unknown.push(what + (d.printWords === undefined ? ' that reports no printWords' : ' whose printWords can\'t be read'));
    });
    sec.querySelectorAll('video').forEach((v) => {
      const where = v.getAttribute('src') || (v.querySelector('source[src]') || { getAttribute: () => 'no src' }).getAttribute('src');
      const what = 'a video (' + where.slice(0, 40) + ')';
      const n = v.dataset.printWords;
      if (n !== undefined && /^\s*\d+\s*$/.test(n)) out.count += parseInt(n, 10);
      else out.unknown.push(what + (n === undefined ? ' with no data-print-words' : ' whose data-print-words can\'t be read'));
    });
    return out;
  }

  /* the visible words of the slide on screen: text whose element is drawn (not hidden, not see-through) */
  function visibleWords(sec) {
    const walk = document.createTreeWalker(sec, NodeFilter.SHOW_TEXT);
    let n = 0;
    for (let t = walk.nextNode(); t; t = walk.nextNode()) {
      const el = t.parentElement;
      if (!el || el.closest('[aria-hidden="true"], script, style')) continue;
      if (el.checkVisibility && !el.checkVisibility({ visibilityProperty: true, opacityProperty: true })) continue;
      n += words(t.textContent).length;
    }
    return n;
  }

  /* evidence first: a picture that arrives on a later press (a data-beat element holding a mark, a
     drawn thing with no words of its own) comes before the words of its own panel (its parent, below
     the slide). A line of five or more words in that panel, on screen before the picture arrives, is
     words ahead of their evidence: the reader gets the conclusion over an empty chart. Words at the
     slide's own level (the headline, a lead) and .source lines are not a panel's words. Returns
     [{ beat, arrives, text }]. */
  const isMark = (el) => !el.children.length && !el.matches('br, wbr, script, style') && !words(el.textContent).length && !el.closest('.source');
  function aheadOfEvidence(sec, i, n) {
    const ahead = [];
    ahead.judged = 0;
    const pics = [...sec.querySelectorAll('[data-beat]')].filter((el) => {
      const k = Number(el.getAttribute('data-beat'));
      return k > 1 && k <= n && (isMark(el) || [...el.querySelectorAll('*')].some(isMark)) &&
        el.parentElement && el.parentElement !== sec;
    });
    const beats = [...new Set(pics.map((el) => Number(el.getAttribute('data-beat'))))].sort((a, b) => a - b);
    ahead.judged = pics.length;
    beats.forEach((k) => {
      window.deck.go(i + 1, k - 1, 'rest');
      pics.filter((el) => Number(el.getAttribute('data-beat')) === k).forEach((pic) => {
        [...pic.parentElement.children].forEach((line) => {
          if (line === pic || line.contains(pic) || line.matches('h1, .title, .source, [aria-hidden="true"]')) return;
          if (isMark(line) || [...line.querySelectorAll('*')].some(isMark)) return;   // another picture, not a line
          const walk = document.createTreeWalker(line, NodeFilter.SHOW_TEXT);
          let shown = '';
          for (let t = walk.nextNode(); t; t = walk.nextNode()) {
            const el = t.parentElement;
            if (!el || el.closest('.source, [aria-hidden="true"], script, style')) continue;
            if (el.checkVisibility && !el.checkVisibility({ visibilityProperty: true, opacityProperty: true })) continue;
            shown += ' ' + t.textContent;
          }
          if (words(shown).length >= 5) ahead.push({ beat: k - 1, arrives: k, text: shown.trim().replace(/\s+/g, ' ') });
        });
      });
    });
    return ahead;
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
      const named = g.getAttribute('aria-label') || (g.closest('[aria-label]') || g).getAttribute('aria-label');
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
      const motionUnknown = new Set(), wordsUnknown = new Set();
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
        add.motionUnknown.forEach((x) => motionUnknown.add(x));
        add.wordsUnknown.forEach((x) => wordsUnknown.add(x));
        add.words.forEach((x) => (x.step === b ? (isSentence(x.text) && captions.push(`beat ${b}, "${x.text.trim().replace(/\s+/g, ' ').slice(0, 60)}"`)) : videoWords.push(x)));
        clock += beatEnd;
        anims.forEach((a) => { try { if (isFinite(a.effect.getComputedTiming().endTime)) a.finish(); } catch (e) { /* already gone */ } });
        stage.endMove();           // the move between slides ends on its own timer in the deck; end it now
      }
      const ahead = aheadOfEvidence(sec, i, n);
      deck.go(i + 1, n, 'rest');
      const scale = drawnToScale(sec);
      deck.go(i + 1, Math.min(n, Math.max(1, s.printBeat || n)), 'rest');
      /* a video's words on a beat other than its own: judged by the beat the video plays at */
      videoWords.forEach((x) => { if (isSentence(x.text)) captions.push(`beat ${x.step}, "${x.text.trim().replace(/\s+/g, ' ').slice(0, 60)}"`); });
      const inside = innerWords(sec);
      rows.push({ s, i, words: visibleWords(sec) + inside.count, countUnknown: inside.unknown, motion: Math.round(clock), loops, captions,
        motionUnknown: [...motionUnknown], wordsUnknown: [...wordsUnknown], scale, ahead });
    });
    deck.go(1, 1, 'rest');

    /* ---- words ---- */
    /* a slide whose piece or video doesn't report its words is not measured: it can warn (the words
       around it already run long) but never pass */
    const wordy = rows.filter((r) => r.words > WORDS);
    wordy.forEach((r) => say(`WARN words: ${name(r.s, r.i)} carries ${r.countUnknown.length ? 'at least ' : ''}${r.words} words at its print beat, over ${WORDS}; cut it to its one claim and the labels its marks need`));
    const counted = rows.filter((r) => !r.countUnknown.length);
    if (!wordy.length && counted.length) {
      const top = counted.reduce((a, r) => (r.words > a.words ? r : a));
      const of = counted.length < rows.length ? `every slide measured (${counted.length} of ${rows.length}) carries` : 'every slide carries';
      say(`PASS words: ${of} ${WORDS} words or fewer (most: ${top.words}, ${name(top.s, top.i)})`);
    }
    rows.filter((r) => r.countUnknown.length).forEach((r) => say(`NOTE words: ${name(r.s, r.i)} is not measured: it has ${r.countUnknown.join(' and ')}, so only the words around it are counted (README, A live piece)`));

    /* ---- motion ---- */
    /* a slide whose piece or video doesn't report is not measured: it can warn (what is seen already
       runs long) but never pass */
    const long = rows.filter((r) => r.motion > MOTION_MS || r.loops);
    long.forEach((r) => say(r.loops
      ? `WARN motion: ${name(r.s, r.i)} has something that never stops moving; motion lands, then rests`
      : `WARN motion: ${name(r.s, r.i)} moves for ${r.motionUnknown.length ? 'at least ' : ''}${(r.motion / 1000).toFixed(1)} s, its presses added up, past about ${MOTION_MS / 1000} s; cut a step, don't speed the rest up`));
    const timed = rows.filter((r) => !r.motionUnknown.length);
    if (!long.length && timed.length) {
      const top = timed.reduce((a, r) => (r.motion > a.motion ? r : a));
      const of = timed.length < rows.length ? `the motion of every slide measured (${timed.length} of ${rows.length})` : 'every slide\'s motion';
      say(`PASS motion: ${of} ends within ${MOTION_MS / 1000} s, its presses added up (longest: ${(top.motion / 1000).toFixed(1)} s, ${name(top.s, top.i)})`);
    }
    rows.filter((r) => r.motionUnknown.length).forEach((r) => say(`NOTE motion: ${name(r.s, r.i)} is not measured: it has ${r.motionUnknown.join(' and ')}, so only the slide around it is timed (README, A live piece)`));

    /* ---- captions ---- */
    const told = rows.filter((r) => r.captions.length);
    told.forEach((r) => say(`WARN captions: ${name(r.s, r.i)} has ${r.captions.length} sentence${r.captions.length > 1 ? 's' : ''} arriving after its marks start moving, narrating the motion: ${r.captions.slice(0, 3).join('; ')}. Let the marks show it; keep the words to the claim and short labels`));
    const read = rows.filter((r) => !r.wordsUnknown.length);
    if (!told.length && read.length) say(`PASS captions: no sentence arrives after a slide's marks start moving${read.length < rows.length ? ` (${read.length} of ${rows.length} slides measured)` : ''}`);
    rows.filter((r) => r.wordsUnknown.length).forEach((r) => say(`NOTE captions: ${name(r.s, r.i)} is not measured: it has ${r.wordsUnknown.join(' and ')}, so its words inside aren't read (README, A live piece)`));

    /* ---- order: evidence first ---- */
    const early = rows.filter((r) => r.ahead.length);
    early.forEach((r) => say(`WARN order: ${name(r.s, r.i)} shows ${r.ahead.length} line${r.ahead.length > 1 ? 's' : ''} before the picture ${r.ahead.length > 1 ? 'they go' : 'it goes'} with: ${r.ahead.slice(0, 3).map((a) => `"${a.text.slice(0, 40)}${a.text.length > 40 ? '…' : ''}" ${a.beat === 1 ? 'on the opening frame' : 'at beat ' + a.beat}, its picture at beat ${a.arrives}`).join('; ')}. Evidence first: bring each line in with its picture or after it, as a short label (under twelve words, no full stop), never ahead of it`));
    const judged = rows.reduce((a, r) => a + r.ahead.judged, 0);
    if (!early.length) say(judged
      ? `PASS order: no panel shows its words before its picture arrives (${judged} picture${judged > 1 ? 's' : ''} arriving on a later press)`
      : 'NOTE order: no picture arrives on a later press, so no panel\'s words could come ahead of one');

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

    say('MEASURED: ' + rows.map((r) => `${r.i + 1}=${r.countUnknown.length ? '?' : ''}${r.words}w/${r.motionUnknown.length ? '?' : ''}${r.motion}ms/${r.wordsUnknown.length ? '?' : ''}${r.captions.length}c`).join(' '));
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
      const waiting = frames.some((f) => !reports.has(f.contentWindow)) || videos.some((v) => v.readyState < 1 && !v.error && !noSource.has(v));
      if (waiting && Date.now() - started < 4000) { setTimeout(check, 50); return; }
      then();
    })();
  }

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
