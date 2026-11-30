/* craft.js: the deck's craft warnings, measured on the deck itself in a real browser (craft.html).

   It plays every beat of every slide, the way a press plays it, and reads what moves from the
   browser's own list of animations; then it shows each slide at its print beat and counts its words.
   It counts meanings, not pixels: a slide of 300 dots with one lit subset is one visual, not 300
   things, so nothing here counts marks or colours.

   words     a slide carries more than WORDS words at its print beat (every visible word: headline,
             labels, numbers, source lines)
   motion    a slide's motion, every press added up (each press: from the press to the last thing
             settling, the move between slides included), runs past MOTION_MS; or something loops
   captions  a sentence arrives after the slide's first marks have started moving: a caption
             narrating the motion. A sentence is five or more words ending in . ! or ?, or twelve or
             more words however it ends. A short label arriving with its own mark is not one, and
             nothing inside .source (a source line) ever is. A mark is anything that moves and holds
             no words: a shape, a bar, a block
   A live piece or a video moves inside itself, out of this page's sight: its motion is reported as
   not measured, never as none.

   craft.html?film=3.2 measures nothing: it plays slide 3's beat 2 for run.py --film to shoot.

   These are warnings: they print WARN and never fail the run. A deck can break one on purpose (log
   the decision); most of the time a warning means something to cut. run.py --prove plants a fault
   for each one. The thresholds pass the densest slide the plugin's owner approved (a summary of four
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
        clock += beatEnd;
        anims.forEach((a) => { try { if (isFinite(a.effect.getComputedTiming().endTime)) a.finish(); } catch (e) { /* already gone */ } });
        stage.endMove();           // the move between slides ends on its own timer in the deck; end it now
      }
      deck.go(i + 1, Math.min(n, Math.max(1, s.printBeat || n)), 'rest');
      rows.push({ s, i, words: visibleWords(sec), motion: Math.round(clock), loops, captions,
        inner: s.piece ? 'a live piece' : sec.querySelector('video') ? 'a video' : '' });
    });
    deck.go(1, 1, 'rest');

    /* ---- words ---- */
    const wordy = rows.filter((r) => r.words > WORDS);
    wordy.forEach((r) => say(`WARN words: ${name(r.s, r.i)} carries ${r.words} words at its print beat, over ${WORDS}; cut it to its one claim and the labels its marks need`));
    if (!wordy.length) { const top = rows.reduce((a, r) => (r.words > a.words ? r : a)); say(`PASS words: every slide carries ${WORDS} words or fewer (most: ${top.words}, ${name(top.s, top.i)})`); }

    /* ---- motion ---- */
    const long = rows.filter((r) => r.motion > MOTION_MS || r.loops);
    long.forEach((r) => say(r.loops
      ? `WARN motion: ${name(r.s, r.i)} has something that never stops moving; motion lands, then rests`
      : `WARN motion: ${name(r.s, r.i)} moves for ${(r.motion / 1000).toFixed(1)} s, its presses added up, past about ${MOTION_MS / 1000} s; cut a step, don't speed the rest up`));
    if (!long.length) { const top = rows.reduce((a, r) => (r.motion > a.motion ? r : a)); say(`PASS motion: every slide's motion ends within ${MOTION_MS / 1000} s, its presses added up (longest: ${(top.motion / 1000).toFixed(1)} s, ${name(top.s, top.i)})`); }
    rows.filter((r) => r.inner).forEach((r) => say(`NOTE motion: ${name(r.s, r.i)} has ${r.inner} that moves inside itself; that motion is not measured, only the slide around it`));

    /* ---- captions ---- */
    const told = rows.filter((r) => r.captions.length);
    told.forEach((r) => say(`WARN captions: ${name(r.s, r.i)} has ${r.captions.length} sentence${r.captions.length > 1 ? 's' : ''} arriving after its marks start moving, narrating the motion: ${r.captions.slice(0, 3).join('; ')}. Let the marks show it; keep the words to the claim and short labels`));
    if (!told.length) say('PASS captions: no sentence arrives after a slide\'s marks start moving');

    say('MEASURED: ' + rows.map((r) => `${r.i + 1}=${r.words}w/${r.motion}ms/${r.captions.length}c`).join(' '));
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

  (function wait(tries) {
    if (window.__deckReady && FILM) { filmBeat(FILM); return; }
    if (window.__deckReady) {
      try { measure(); } catch (e) { say('FAIL craft: measuring stopped with an error: ' + e.message); finish(); }
      return;
    }
    if (tries > 200) { say('FAIL craft: the deck never said it was ready (deck.js did not finish loading)'); finish(); return; }
    setTimeout(() => wait(tries + 1), 25);
  })(0);
})();
