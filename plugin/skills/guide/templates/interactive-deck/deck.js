/* deck.js: builds the slides from slides.js and runs the show. No build step, no network.

   Three views of one deck, picked by the # part of the address:
     index.html               the audience view: fullscreen-first, nothing on screen but the slide
     index.html#presenter     the presenter view: this beat, the next press, the notes, a clock
     index.html#print         every slide at its print beat, one page each, for a PDF
   #3 or #3.2 opens slide 3 (beat 2), at rest; #presenter-3.2 is the presenter view there. The view
   lives in the # part because a deck published as a claude.ai Artifact is handed only that part of
   its link (letters, digits and hyphens), so there the deck writes #3-2 and reads both. The older
   ?view=presenter and ?print=1 still work from a folder.

   Hosted (inside another page's frame, as an Artifact is; never a local copy shown in a preview
   pane, which behaves as it does from the folder), a few things work differently, and the
   deck says so instead of failing quietly: no second window is opened (one opened from an Artifact
   comes up broken). When the page carries its own Artifact link (written by /publish as
   <meta name="artifact-link">), the other view opens from a real link to it in a new tab, which
   claude.ai opens outside the Artifact's sandbox; without one, a notice names the link to open in a
   second tab instead. Full screen is asked for from a key or a visible control (a request with no
   answer counts as refused), printing is left to the deck's folder, and the first click on the slide
   gives the keys focus.

   The motion building blocks (data-in, data-stagger, data-build, data-count, .at-k) are prepared
   once per slide and played by setBeat; their look lives in deck.css tokens (README, "Motion").

   Windows stay in step by sending the full position (never a change), stamped with the time it was
   made, and repeating it every second; the newest stamp wins. So one dropped message can't leave two
   windows apart, and a reloaded window asks where the talk is and arrives there at rest. The link uses
   the window that opened it (works from a folder, file://) and a BroadcastChannel (works over http). */
(function () {
  'use strict';

  const DECK = window.DECK || { slides: [] };
  const SLIDES = DECK.slides;
  const LAST = SLIDES.length - 1;
  const params = new URLSearchParams(location.search);
  /* the view and the place: #presenter-3.2, #print, #3.2 (or #3-2, the form a hosted page keeps) */
  const ADDRESS = /^#(?:(presenter|print)(?:-|$))?(?:(\d+)(?:[.-](\d+))?)?/;
  const roleIn = (hash) => {
    const r = (String(hash).match(ADDRESS) || [])[1];
    return params.get('view') === 'presenter' || r === 'presenter' ? 'presenter'
      : params.has('print') || r === 'print' ? 'print' : 'audience';
  };
  const ROLE = roleIn(location.hash);
  /* hosted: inside another page's frame, as a claude.ai Artifact is. A deck opened from its folder
     (file:) or from a server on this machine is never hosted, even framed (an editor's or an app's
     preview pane): it keeps the folder's behaviour, printing included. */
  const LOCAL = location.protocol === 'file:' ||
    /^(?:localhost|127(?:\.\d{1,3}){3}|\[::1\]|[^/]+\.localhost)$/i.test(location.hostname);
  const HOSTED = !LOCAL && (() => { try { return window.top !== window; } catch (e) { return true; } })();
  /* the deck's own Artifact link, hosted only: a hosted page can't read it, so the publishing step
     writes it into the page, <meta name="artifact-link" content="https://claude.ai/artifact/<id>">.
     Only that form, the one tested end to end (the /code/artifact/ form is not accepted). */
  const ARTIFACT_LINK = /^https:\/\/claude\.ai\/artifact\/[A-Za-z0-9_-]+/;
  const OWN_LINK = (() => {
    const m = document.querySelector('meta[name="artifact-link"]');
    const found = HOSTED && m && String(m.content || '').trim().match(ARTIFACT_LINK);
    return found ? found[0] : '';
  })();
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const css = getComputedStyle(document.documentElement);
  const px = (name, fallback) => parseFloat(css.getPropertyValue(name)) || fallback;
  const toMs = (v, fallback) => {
    v = String(v || '').trim();
    return v.endsWith('ms') ? parseFloat(v) : v.endsWith('s') ? parseFloat(v) * 1000 : fallback;
  };
  const ms = (name, fallback) => toMs(css.getPropertyValue(name), fallback);
  const word = (name, fallback) => css.getPropertyValue(name).trim() || fallback;
  const W = px('--slide-w', 1600), H = px('--slide-h', 900);
  const MOVE = ms('--move', 420);
  const MOVE_KIND = ['fade', 'push', 'none'].includes(word('--slide-move', 'fade')) ? word('--slide-move', 'fade') : 'fade';
  const ENTER = word('--enter', 'rise');
  const STAGGER = ms('--stagger', 110), ARRIVE = ms('--arrive-delay', 160), COUNT = ms('--count', 1200);
  const COUNT_EASE = word('--ease-settle', 'ease-out');
  const FINISH_MS = 180;            // a press mid-beat fast-forwards the beat to its end over this long

  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const beatsOf = (i) => Math.max(1, (SLIDES[i] && SLIDES[i].beats || []).length);
  const printBeatOf = (i) => clamp(SLIDES[i].printBeat || beatsOf(i), 1, beatsOf(i));
  const noteFor = (i, b) => {
    const s = SLIDES[i];
    if (!s) return '';
    return DECK.notes === 'slide' ? (s.note || '') : ((s.beats || [])[b - 1] || {}).note || '';
  };

  /* A slide's title in words, for the presenter's list and for screen readers: its heading, or its id */
  const titles = SLIDES.map((s) => {
    const t = document.createElement('template');
    t.innerHTML = s.html || '';
    const h = t.content.querySelector('h1, h2');
    if (h) h.querySelectorAll('br, div, p, li').forEach((x) => { x.before(' '); x.append(' '); });   // a line break reads as a space
    return String((h && h.textContent) || s.id || '').replace(/\s+/g, ' ').trim();
  });
  const slideName = (i) => `Slide ${i + 1} of ${SLIDES.length}${titles[i] ? ': ' + titles[i] : ''}`;

  /* Each slide's own css, once per document */
  const style = document.createElement('style');
  style.textContent = SLIDES.map((s) => s.css || '').join('\n');
  document.head.appendChild(style);

  /* ------------------------------------------------------------------ motion building blocks */
  /* prepare() turns the attributes into plain beats once, when a slide is built:
       data-stagger   each child takes the parent's beat and entrance, and its place in the order
       data-build     child k (from 0) arrives at beat start + k
       data-in        an element with no data-beat arrives at beat 1, on arrival
       draw           every stroked shape inside gets pathLength="1", so one dash covers it
       data-count     the final text is kept (it holds the space); a second line runs the count, when
                      the text holds one number written the way readCount reads it */
  const ENTRANCES = ['rise', 'fade', 'reveal', 'reveal-up', 'scale', 'draw', 'none'];
  const SHAPES = 'path, line, polyline, polygon, circle, ellipse, rect';
  /* The one number in a data-count text, or null when there is none, more than one ("Q3 2026: 40%"),
     or one that could be read two ways: only 1,234.5 is read (commas between thousands, a point before
     decimals), so "2,5%", "1 600", "1.600", ".25" and "2½" are not. Raised and lowered digits belong to a
     unit ("1,200 m²", "40% less CO₂") and are left alone. The deck shows what it can't read whole, with no
     count, since a count would pass through wrong figures; the checks fail on it. Keep in step with checks.js. */
  function readCount(text) {
    const found = text.match(/\d(?:[\d.,'’\s]*\d)?/g) || [];
    const n = found[0];
    if (found.length !== 1 || /[¼-¾⅐-⅟↉]/.test(text) || /[.,]/.test(text[text.indexOf(n) - 1] || '') || !/^(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?$/.test(n) || /^[1-9]\d{0,2}\.\d{3}$/.test(n)) return null;
    const at = text.indexOf(n), minus = text[at - 1] === '-' ? 1 : 0;
    return { index: at - minus, raw: text.slice(at - minus, at + n.length) };
  }
  function prepare(sec) {
    sec.querySelectorAll('[data-stagger], [data-build]').forEach((host) => host.classList.add('motion-host'));
    sec.querySelectorAll('[data-stagger]').forEach((host) => {
      [...host.children].forEach((c, i) => {
        if (!c.dataset.beat) c.dataset.beat = host.dataset.beat || '1';
        if (!c.dataset.in) c.dataset.in = host.dataset.in || ENTER;
        c.__order = i;
        c.__host = host;
      });
    });
    sec.querySelectorAll('[data-build]').forEach((host) => {
      const start = Math.max(1, parseInt(host.dataset.build, 10) || 1);
      [...host.children].forEach((c, i) => {
        if (!c.dataset.beat) c.dataset.beat = String(start + i);
        if (!c.dataset.in) c.dataset.in = host.dataset.in || ENTER;
        c.classList.add('build-item');
      });
    });
    sec.querySelectorAll('[data-in], [data-beat]').forEach((el) => {
      if (el.classList.contains('motion-host')) return;
      if (!el.dataset.beat) el.dataset.beat = '1';
      if (!ENTRANCES.includes(el.dataset.in)) el.dataset.in = ENTER;
      if (el.dataset.in === 'draw') {
        (el.matches(SHAPES) ? [el] : [...el.querySelectorAll(SHAPES)]).forEach((shape) => {
          shape.setAttribute('pathLength', '1');
          shape.classList.add('drawn');
        });
      }
    });
    sec.querySelectorAll('[data-count]').forEach((el) => {
      const text = el.textContent.trim();
      const start = String(el.dataset.count).trim();
      const m = readCount(text), from = start ? readCount(start) : { raw: '0' };
      if (!m || !from || (start && from.raw !== start)) return;
      const raw = m.raw;
      el.__count = {
        pre: text.slice(0, m.index), post: text.slice(m.index + raw.length),
        from: parseFloat(from.raw.replace(/,/g, '')),
        to: parseFloat(raw.replace(/,/g, '')),
        dec: (raw.split('.')[1] || '').length, commas: raw.includes(','),
      };
      el.textContent = '';
      const fin = document.createElement('span');
      fin.className = 'count-final';
      fin.textContent = text;
      const run = document.createElement('span');
      run.className = 'count-run';
      run.setAttribute('aria-hidden', 'true');
      el.append(fin, run);
    });
  }

  /* when an entering element starts: its place in a stagger (at its parent's --stagger), plus the
     wait on arrival */
  const delayOf = (el, arriving) => {
    const step = el.__host ? toMs(getComputedStyle(el.__host).getPropertyValue('--stagger'), STAGGER) : STAGGER;
    return (arriving ? ARRIVE : 0) + (el.__order || 0) * step;
  };

  /* A count runs on a Web Animation with no keyframes, so a press mid-beat (finish), which speeds
     up every animation on the slide, speeds the count up too; each frame writes its progress. */
  const counting = new Set();
  let ticking = false;
  function formatCount(c, v) {
    const n = c.commas
      ? v.toLocaleString('en-US', { minimumFractionDigits: c.dec, maximumFractionDigits: c.dec })
      : v.toFixed(c.dec);
    return c.pre + n + c.post;
  }
  function startCount(el, delay) {
    landCount(el);
    const c = el.__count;
    const a = new Animation(new KeyframeEffect(el, null, { duration: COUNT, delay, easing: COUNT_EASE, fill: 'both' }), document.timeline);
    el.__anim = a;
    el.classList.add('counting');
    el.lastChild.textContent = formatCount(c, c.from);
    a.onfinish = () => landCount(el);
    a.play();
    counting.add(el);
    if (!ticking) { ticking = true; requestAnimationFrame(tickCounts); }
  }
  function tickCounts() {
    counting.forEach((el) => {
      const a = el.__anim, c = el.__count;
      if (!a || a.playState === 'finished') { landCount(el); return; }
      const p = a.effect.getComputedTiming().progress || 0;
      el.lastChild.textContent = formatCount(c, c.from + (c.to - c.from) * p);
    });
    if (counting.size) requestAnimationFrame(tickCounts); else ticking = false;
  }
  function landCount(el) {
    if (el.__anim) { el.__anim.onfinish = null; el.__anim.cancel(); el.__anim = null; }
    counting.delete(el);
    el.classList.remove('counting');
    if (el.lastChild) el.lastChild.textContent = '';
  }

  /* Play a video or a sound. A browser refuses sound in a window nobody has clicked or typed in (one
     reloaded mid-talk and driven from the presenter view): then it plays without its sound rather than
     stand still, and with it again once the window has been used. */
  function playMedia(v) {
    if (v.__hushed && navigator.userActivation && navigator.userActivation.hasBeenActive) { v.muted = false; v.__hushed = false; }
    v.play().catch((e) => {
      if (e.name !== 'NotAllowedError' || v.muted) return;           // paused again before it began, or no such file
      v.muted = v.__hushed = true;
      v.play().catch(() => {});
    });
  }

  /* ------------------------------------------------------------------ the stage */
  /* A Stage draws every slide into a box and scales the 1600 x 900 slide to fit it.
     live: false draws live pieces as an empty frame (the presenter's next-press preview). */
  class Stage {
    constructor(host, { live = true, pips = false } = {}) {
      this.live = live;
      this.i = null;
      this.el = document.createElement('div');
      this.el.className = 'stage';
      this.inner = document.createElement('div');
      this.inner.className = 'stage-inner';
      this.el.appendChild(this.inner);
      this.sections = SLIDES.map((s, i) => this.build(s, i));
      if (pips) {
        this.pips = document.createElement('div');
        this.pips.className = 'pips';
        this.el.appendChild(this.pips);
      }
      host.appendChild(this.el);
      new ResizeObserver(() => this.fit()).observe(this.el);
      this.fit();
    }

    build(s, i) {
      const sec = document.createElement('section');
      sec.className = 'slide';
      sec.dataset.slide = s.id;
      sec.dataset.index = i;
      sec.setAttribute('role', 'group');
      sec.setAttribute('aria-roledescription', 'slide');
      sec.setAttribute('aria-label', slideName(i));
      sec.innerHTML = s.html || '';
      /* the presenter's copies of a slide are silent: the room's window plays the sound */
      if (ROLE === 'presenter') sec.querySelectorAll('video, audio').forEach((v) => { v.muted = true; });
      if (s.layout) sec.classList.add('layout-' + s.layout);
      prepare(sec);
      const slot = sec.querySelector('[data-piece]');
      if (s.piece && slot) {
        slot.classList.add('piece', s.piece.frame === 'device' ? 'piece-device' : 'piece-window');
        if (this.live) {
          const f = document.createElement('iframe');
          f.dataset.src = s.piece.src;
          f.title = s.piece.title || 'Live piece';
          slot.appendChild(f);
        } else {
          slot.innerHTML = '<div class="piece-off">Live piece</div>';
        }
      }
      this.inner.appendChild(sec);
      return sec;
    }

    fit() {
      const r = this.el.getBoundingClientRect();
      if (!r.width || !r.height) return;
      const s = Math.min(r.width / W, r.height / H);
      this.inner.style.transform = `scale(${s}) translate(-50%, -50%)`;
    }

    /* Show slide i at beat b. mode 'play' plays beat b's entrance; 'rest' shows its resting frame;
       'start' shows the frame before beat b and waits for a press (the deck's first slide only). */
    show(i, b, mode, { move = false } = {}) {
      const prev = this.i;
      const sec = this.sections[i];
      if (!sec) return;
      let arriving = false;
      if (prev !== i) {
        this.endMove();
        this.sections.forEach((x, k) => x.classList.toggle('current', k === i));
        /* the move between slides (--slide-move) plays going forward only; back and jumps cut */
        if (move && mode === 'play' && prev !== null && MOVE_KIND !== 'none' && !reduced.matches) {
          arriving = true;
          this.sections[prev].classList.add('leaving');
          void this.el.offsetWidth;
          this.el.classList.add('moving', 'move-' + MOVE_KIND);
          this.moveTimer = setTimeout(() => this.endMove(), MOVE);
        }
        this.i = i;
        this.loadNear(i);
        this.quietOthers(sec);
      }
      if (mode === 'start') this.apply(sec, b - 1, false, false);
      else {
        this.setBeat(sec, b, mode === 'play', arriving);
        this.pieceStep(i, b, mode);
      }
      this.tellVisible();
      if (this.pips) {
        const n = beatsOf(i);
        this.pips.innerHTML = n > 1 ? Array.from({ length: n }, (_, k) =>
          `<i class="${k + 1 < b ? 'on' : k + 1 === b ? 'now' : ''}"></i>`).join('') : '';
      }
    }

    /* Only the slide on screen plays: a video or a sound stops as its slide is left, and one set to
       autoplay starts as its slide arrives (data-play-at ones are played by their beat, in apply). */
    quietOthers(sec) {
      this.sections.forEach((x) => x.querySelectorAll('video, audio').forEach((v) => {
        if (x === sec && (!v.autoplay || v.dataset.playAt)) return;
        if (x === sec && this.live && !this.still) playMedia(v); else v.pause();
      }));
    }

    endMove() {
      clearTimeout(this.moveTimer);
      this.sections.forEach((x) => x.classList.remove('leaving'));
      this.el.classList.remove('moving', 'move-fade', 'move-push');
    }

    /* Beat b of a slide. Playing starts from beat b - 1 at rest, so a beat always plays from the
       frame before it, whatever was on screen; at rest (back, a jump, print, the still mirror,
       reduced motion) everything lands on its resting frame at once. */
    setBeat(sec, b, playing, arriving = false) {
      const play = playing && !reduced.matches;
      if (play) this.apply(sec, b - 1, false, false);
      this.apply(sec, b, play, arriving);
    }

    apply(sec, b, play, arriving) {
      if (!play) sec.classList.add('instant');
      const n = beatsOf(+sec.dataset.index);
      for (let k = 1; k <= Math.max(n, 12); k++) sec.classList.toggle('at-' + k, k <= b);
      sec.dataset.at = b;
      const entering = [];
      sec.querySelectorAll('[data-beat]').forEach((el) => {
        const k = +el.dataset.beat;
        el.classList.toggle('shown', k <= b);
        el.classList.remove('enter');
        if (play && k === b && !el.classList.contains('motion-host')) entering.push(el);
      });
      /* build-up lists: the newest item that has arrived stays full; earlier ones step back */
      sec.querySelectorAll('[data-build]').forEach((host) => {
        const items = [...host.children].filter((c) => c.classList.contains('build-item'));
        const newest = Math.max(0, ...items.map((c) => +c.dataset.beat).filter((k) => k <= b));
        items.forEach((c) => c.classList.toggle('past', +c.dataset.beat < newest));
      });
      if (entering.length) {
        void sec.offsetWidth;             // restart the entrances on a replay
        entering.forEach((el) => {
          el.style.setProperty('--d', delayOf(el, arriving) + 'ms');
          el.classList.add('enter');
        });
      }
      /* count up: plays on its beat; otherwise shows its final text */
      sec.querySelectorAll('[data-count]').forEach((el) => {
        if (!el.__count) return;
        const owner = el.closest('[data-beat]');
        const k = owner ? +owner.dataset.beat : 1;
        if (play && k === b) startCount(el, delayOf(owner || el, arriving));
        else landCount(el);
      });
      /* a video with data-play-at="k" plays when beat k plays; at rest it shows its last frame */
      sec.querySelectorAll('video[data-play-at]').forEach((v) => {
        const k = +v.dataset.playAt;
        v.pause();
        if (b === k && play) { v.currentTime = 0; playMedia(v); }
        else if (b >= k) { const end = () => { v.currentTime = Math.max(0, v.duration - 0.05); }; if (v.readyState >= 1) end(); else v.addEventListener('loadedmetadata', end, { once: true }); }
        else v.currentTime = 0;
      });
      if (!play) {
        void sec.offsetWidth;             // commit the resting styles before transitions come back
        sec.classList.remove('instant');
      }
    }

    /* A still mirror tells its live pieces they're hidden, so they pause and cost the room nothing. */
    tellVisible() {
      this.sections.forEach((x, k) => this.tellPieces(k, { type: 'deck:visible', visible: k === this.i && !this.still }));
    }

    /* What is still moving on this slide, read from the browser's own list of running animations. */
    running() {
      const sec = this.sections[this.i];
      if (!sec || !sec.getAnimations) return [];
      const scope = [sec, ...this.inner.querySelectorAll('.slide.leaving')];
      return scope.flatMap((x) => x.getAnimations({ subtree: true })).filter((a) => {
        const t = a.effect && a.effect.getComputedTiming();
        return a.playState === 'running' && t && isFinite(t.endTime) && t.progress !== null;
      });
    }
    playing() { return this.running().length > 0 || this.el.classList.contains('moving'); }

    /* A press mid-beat: fast-forward whatever is still moving on this slide. True if anything was. */
    finish() {
      const running = this.running();
      running.forEach((a) => {
        const left = a.effect.getComputedTiming().endTime - (a.currentTime || 0);
        if (left > FINISH_MS) a.playbackRate = left / FINISH_MS;
      });
      if (running.length && this.el.classList.contains('moving')) {
        clearTimeout(this.moveTimer);
        this.moveTimer = setTimeout(() => this.endMove(), FINISH_MS + 40);
      }
      return running.length > 0;
    }

    /* Live pieces load for this slide and its neighbors only. */
    loadNear(i) {
      [i, i + 1, i - 1].forEach((k) => this.loadPieces(k));
    }
    loadPieces(k) {
      const sec = this.sections[k];
      if (!sec) return;
      sec.querySelectorAll('iframe[data-src]').forEach((f) => {
        if (!f.src) f.src = f.dataset.src;
      });
    }
    frames(k) {
      const sec = this.sections[k];
      return sec ? [...sec.querySelectorAll('iframe[data-src]')].filter((f) => f.src && f.contentWindow) : [];
    }
    tellPieces(k, msg) {
      this.frames(k).forEach((f) => f.contentWindow.postMessage(msg, '*'));
    }
    pieceStep(k, b, mode) {
      this.tellPieces(k, { type: 'deck:step', step: b, mode: mode === 'play' && !reduced.matches ? 'play' : 'rest' });
    }
    ownsFrame(win) {
      for (let k = 0; k < this.sections.length; k++) {
        if (this.frames(k).some((f) => f.contentWindow === win)) return k;
      }
      return -1;
    }
  }

  /* ------------------------------------------------------------------ position and link */
  /* The position every window shares, sent whole on every move and every second:
       i, b    the slide and beat
       mode    'play' (the beat was played), 'rest' (shown at rest) or 'start' (waiting for the first press)
       play    a token for the move: a new one means a new move; the same one is never played twice
       fin     the play token of a beat a press finished, so every window finishes it too
       c       contrast;  at  when the move was made (the newest wins)
     A window that opens or reloads arrives at rest, and never drags the room back: its own position
     is the oldest there is until someone presses a key. */
  const ID = ROLE + '-' + Math.random().toString(36).slice(2, 8);
  const state = { i: 0, b: 1, mode: 'rest', play: 0, fin: 0, c: 'regular', at: 0 };
  const peers = new Set();
  let bc = null;
  if (ROLE !== 'print') {               // the print view never joins the link: it shows every slide at its print beat
    try { bc = new BroadcastChannel('deck:' + (DECK.title || 'deck')); } catch (e) { bc = null; }
  }
  const heardFrom = {};                 // role -> when a window in that view last spoke (0 once it said goodbye)
  /* what the presenter knows of the audience window (the room) */
  const room = { heard: 0, bye: 0, i: -1, b: 0, quiet: false, live: false, play: 0, offSince: 0 };
  let joined = false;                   // has this window moved, or followed a move, yet
  const bootAt = Date.now();            // a move older than this window is never played here
  let movedAt = 0;                      // when this window last made a move
  const stages = [];
  let onMove = () => {};

  /* Drawing detection (audience only). macOS stops drawing a window on another Space or under
     other windows; its timers keep running, so it would still answer "in step". Each drawn frame
     stamps the time; no frame for QUIET_MS means the window isn't drawing, and the first frame after
     such a gap sends the position at once. */
  const QUIET_MS = 2000;
  let lastFrame = Date.now();
  const quiet = () => Date.now() - lastFrame > QUIET_MS;

  function send(kind, extra) {
    const msg = Object.assign({ app: 'deck-link', deck: DECK.title, from: ID, role: ROLE, kind }, extra || {});
    peers.forEach((w) => { try { if (!w.closed) w.postMessage(msg, '*'); } catch (e) { /* closed */ } });
    if (bc) bc.postMessage(msg);
  }
  const report = () => ROLE === 'audience' && stages[0] ? { quiet: quiet(), live: stages[0].playing() } : {};
  const share = () => send('state', Object.assign({ state: Object.assign({}, state) }, report()));

  function stamp() { state.at = Math.max(Date.now(), state.at + 1); }

  /* Move to (i, b) in mode 'play', 'rest' or 'start'. Shared with every other window unless it came
     from one (then its play and fin tokens come with it). */
  function go(i, b, mode, { remote = false, move = true, play, fin } = {}) {
    i = clamp(i | 0, 0, LAST);
    b = clamp(b | 0 || 1, 1, beatsOf(i));
    state.i = i;
    state.b = b;
    state.mode = mode;
    if (remote) { state.play = play || state.play; state.fin = fin || 0; }
    else { stamp(); state.play = state.at; state.fin = 0; movedAt = Date.now(); }
    joined = true;
    stages.forEach((s) => s.show(i, b, s.still && mode === 'play' ? 'rest' : mode, { move: move && !s.snap }));
    if (ROLE !== 'print') { try { history.replaceState(null, '', hashFor(ROLE)); } catch (e) { /* the frame refused */ } }
    if (!remote) share();
    if (started) { dismissHint(); dismissHeld(); }                 // a move, from any window
    if (said.textContent !== slideName(i)) said.textContent = slideName(i);
    onMove(mode);
  }

  /* A press mid-beat finishes it in every window; the next press always moves on. */
  function finishBeat({ remote = false } = {}) {
    state.fin = state.play;
    stages.forEach((s) => s.finish());
    if (!remote) { stamp(); share(); }
    onMove('finish');
  }

  function setContrast(c, { remote = false } = {}) {
    state.c = c === 'high' ? 'high' : 'regular';
    document.documentElement.dataset.contrast = state.c;
    if (!remote) { stamp(); share(); }
  }

  /* Is the beat on screen still playing? The presenter asks the room when one is linked, since the
     room's screen is the one that counts; until the room has reported on this move, a beat that was
     just played counts as playing. */
  const roomLinked = () => room.heard && !room.bye && Date.now() - room.heard < 3000;
  function playingNow() {
    if (state.mode !== 'play' || state.fin === state.play) return false;
    if (ROLE === 'presenter' && roomLinked() && !room.quiet) {
      if (room.play === state.play) return room.live;
      return Date.now() - movedAt < 1500;
    }
    return !!stages[0] && stages[0].playing();
  }
  /* What the next press will do: 'play' the waiting first beat, 'finish' the beat, or 'next'. */
  const pressWill = () => state.mode === 'start' ? 'play' : playingNow() ? 'finish' : 'next';

  function next() {
    const will = pressWill();
    if (will === 'play') return go(state.i, state.b, 'play', { move: false });
    if (will === 'finish') return finishBeat();
    if (state.b < beatsOf(state.i)) go(state.i, state.b + 1, 'play');
    else if (state.i < LAST) go(state.i + 1, 1, 'play');
  }
  function prev() {
    if (state.b > 1) go(state.i, state.b - 1, 'rest');
    else if (state.i > 0) go(state.i - 1, beatsOf(state.i - 1), 'rest');
    else if (state.mode !== 'rest') go(0, 1, 'rest');
  }

  function onLink(d, source) {
    if (ROLE === 'print' || !d || d.app !== 'deck-link' || d.deck !== DECK.title || d.from === ID) return;
    if (source && source !== window) peers.add(source);
    heardFrom[d.role] = d.kind === 'bye' ? 0 : Date.now();
    if (OWN_LINK) syncTabLinks();
    if (d.kind === 'hello' && d.role !== ROLE) dismissHeld();   // the other view just opened: the notice on how to open it is done
    if (d.role === 'audience') {
      if (d.kind === 'bye') { room.bye = Date.now(); return; }
      room.heard = Date.now(); room.bye = 0;
      if (d.state) { room.i = d.state.i; room.b = d.state.b; room.play = d.state.play; }
      if (d.quiet !== undefined) room.quiet = d.quiet;
      if (d.live !== undefined) room.live = d.live;
    }
    if (d.kind === 'hello') { share(); return; }
    if ((d.kind !== 'state' && d.kind !== 'live') || !d.state || d.state.at <= state.at) return;
    const s = d.state;
    state.at = s.at;
    if (s.c !== state.c) setContrast(s.c, { remote: true });
    if (s.play !== state.play) {
      /* a new move: played here only when it is the next step from where this window stands */
      const step = (s.i === state.i && s.b === state.b && state.mode === 'start') ||
        (s.i === state.i && s.b === state.b + 1) ||
        (s.i === state.i + 1 && s.b === 1 && state.b === beatsOf(state.i));
      const play = s.mode === 'play' && step && (joined || (state.mode === 'start' && s.at > bootAt));
      const mode = s.mode === 'start' ? 'start' : play ? 'play' : 'rest';
      go(s.i, s.b, mode, { remote: true, move: play && s.i !== state.i, play: s.play, fin: s.fin });
      if (play && s.fin === s.play) finishBeat({ remote: true });
    } else if (s.fin === s.play && state.fin !== state.play) {
      finishBeat({ remote: true });
    }
  }
  addEventListener('message', (e) => {
    const d = e.data || {};
    if (d.app === 'deck-link') return onLink(d, e.source);
    /* messages from live pieces */
    for (const s of stages) {
      const k = s.ownsFrame(e.source);
      if (k < 0) continue;
      if (d.type === 'piece:ready') {
        const b = ROLE === 'print' ? printBeatOf(k) : (k === state.i ? state.b : 1);
        e.source.postMessage({ type: 'deck:step', step: b, mode: 'rest' }, '*');
        e.source.postMessage({ type: 'deck:visible', visible: ROLE === 'print' || (k === state.i && !s.still) }, '*');
        piecesReady.add(e.source);
      }
      if (d.type === 'piece:key') onKey(Object.assign({ preventDefault() {} }, d));
      return;
    }
  });
  if (bc) bc.onmessage = (e) => onLink(e.data, null);
  if (window.opener && ROLE !== 'print') peers.add(window.opener);

  /* What a screen reader is told: the slide, each time it changes (a beat on the same slide says nothing).
     Read out, never seen; styled here, not in deck.css, so an older deck given this file never shows it. */
  const said = document.createElement('div');
  said.setAttribute('aria-live', 'polite');
  said.style.cssText = 'position: fixed; left: 0; top: 0; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap';

  /* a small notice at the foot of the window, for a few seconds; one that names a link to open stays
     until it is closed, with a button that copies the link (or selects it, where copying is refused) */
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.setAttribute('role', 'status');
  let toastTimer;
  function notify(text, { link = '', hold = false } = {}) {
    toast.textContent = '';
    const p = document.createElement('span');
    p.textContent = text;
    toast.appendChild(p);
    if (link) {
      const code = document.createElement('code');
      code.className = 'toast-link';
      code.textContent = link;
      toast.append(' ', code);
      const copy = document.createElement('button');
      copy.className = 'toast-close toast-copy';
      copy.textContent = 'Copy link';
      const pick = () => {
        const r = document.createRange();
        r.selectNodeContents(code);
        const sel = getSelection();
        sel.removeAllRanges(); sel.addRange(r);
        copy.textContent = 'Selected: press Cmd-C or Ctrl-C';
      };
      copy.addEventListener('click', () => {
        try { navigator.clipboard.writeText(link).then(() => { copy.textContent = 'Copied'; }, pick); } catch (e) { pick(); }
      });
      toast.appendChild(copy);
    }
    if (hold) {
      const x = document.createElement('button');
      x.className = 'toast-close';
      x.textContent = 'Close';
      x.addEventListener('click', () => toast.classList.remove('open'));
      toast.appendChild(x);
    }
    toast.classList.add('open');
    toast.classList.toggle('held', hold);
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('open'), hold ? 60000 : 6000);
  }

  /* The address of this deck in another view. Only the deck's own ?view and ?print are dropped; any
     other part of the address (a hosted page's own) is kept exactly as it is. */
  const SEP = HOSTED ? '-' : '.';   // a hosted page keeps only letters, digits and hyphens after the #
  const here = () => String(state.i + 1) + (state.b > 1 ? SEP + state.b : '');
  const hashFor = (role) => '#' + (role === 'presenter' ? 'presenter-' + here() : role === 'print' ? 'print' : here());
  function linkFor(role) {
    let search = location.search;
    if (params.has('view') || params.has('print')) {
      const q = new URLSearchParams(search);
      q.delete('view'); q.delete('print');
      search = q.toString() ? '?' + q : '';
    }
    return location.href.split(/[?#]/)[0] + search + hashFor(role);
  }
  /* go to another view of this deck: a change of the # part alone doesn't reload a page, so reload */
  function goTo(url) {
    if (url.split('#')[0] === location.href.split('#')[0]) { location.replace(url); location.reload(); }
    else location.href = url;
  }
  /* The link a viewer opens in a second tab, since a hosted page never opens a second window. A hosted
     page can't read its own public link (a claude.ai Artifact passes on no referrer, and the frame's own
     address is the host's sandbox), so it is the link written into the page; failing that, a host that
     passes it on as the referrer. The notice shows it whole, with a button that copies it. */
  function tabLink(role) {
    const tail = role === 'presenter' ? '#presenter' : '';
    if (OWN_LINK) return OWN_LINK + tail;
    let ref = '';
    try { ref = document.referrer || ''; } catch (e) { /* none */ }
    const known = HOSTED && ref.match(ARTIFACT_LINK);  // an Artifact's own link only
    return known ? known[0] + tail : '';               // never the ? part: it can carry a private share key
  }
  function cantOpen(role) {
    const link = tabLink(role);
    const why = 'From a hosted link the deck doesn’t open a second window: it would come up broken.';
    if (!HOSTED) notify('The browser blocked the new window. Allow pop-ups for this page, then press the key again.');
    else if (role === 'presenter') {
      notify(link ? why + ' Open this link in a new tab for the presenter view; the tabs stay in step:'
        : why + ' Open this deck’s link in a new tab with #presenter at the end (in place of any # part) for the presenter view; the tabs stay in step.',
      { link, hold: true });
    } else {
      notify(link ? why + ' Open this link in a new tab for the audience view; it follows this one:'
        : why + ' Open this deck’s link in a new tab without the #presenter part for the audience view; it follows this one.',
      { link, hold: true });
    }
  }
  /* Hosted with its own link written in: the other view opens from a real link to that link, in a new
     tab. claude.ai opens a link clicked inside an Artifact itself, as an ordinary tab outside the
     Artifact's sandbox, so the view comes up whole. A notice with the link stays until the new tab says
     hello, so where nothing opened (a host that refuses pop-ups) the link is there to copy.
     A view already open in another tab isn't opened twice: a stray P on the room's screen would put
     the notes there. claude.ai catches a link's click before the page can cancel it, so while that
     view is open its link has no address at all, and P doesn't click it. */
  const tabLinks = {};                  // role -> the <a> that opens it: the visible Presenter view control, or a hidden one
  const viewOpen = (role) => Date.now() - (heardFrom[role] || 0) < 3000;
  const alreadyOpen = (role) => notify(role === 'presenter' ? 'The presenter view is already open in another tab.' : 'The audience view is already open in another tab.');
  function syncTabLinks() {
    for (const role in tabLinks) {
      if (viewOpen(role)) tabLinks[role].removeAttribute('href'); else tabLinks[role].href = tabLink(role);
    }
  }
  function useAsTabLink(role, a) {
    a.target = '_blank';
    tabLinks[role] = a;
    syncTabLinks();
    a.addEventListener('click', (e) => {
      if (!a.hasAttribute('href') || viewOpen(role)) { e.preventDefault(); alreadyOpen(role); return; }
      notify(role === 'presenter'
        ? 'The presenter view opens in a new tab. If none opened, open this link in a new tab; the tabs stay in step:'
        : 'The audience view opens in a new tab. If none opened, open this link in a new tab; it follows this one:',
      { link: tabLink(role), hold: true });
    });
  }
  function openTab(role) {
    if (viewOpen(role)) { alreadyOpen(role); return; }
    if (!tabLinks[role]) {
      const a = document.createElement('a');
      a.hidden = true;
      useAsTabLink(role, a);
      document.body.appendChild(a);
    }
    syncTabLinks();
    tabLinks[role].click();
  }
  if (OWN_LINK) setInterval(syncTabLinks, 500);
  /* Open the other view in a second window, from a folder or a server. Hosted, never: a window opened
     from inside a claude.ai Artifact keeps the host's sandbox and opens the sandbox's own address, and
     it comes up broken rather than refused, so hosted the deck opens the view from a real link in a new
     tab when it knows its own link, and otherwise says to open it in a second tab. */
  const wins = {};
  function openWindow(role, name, features) {
    if (HOSTED) { if (OWN_LINK) openTab(role); else cantOpen(role); return null; }
    const old = wins[name];
    if (old && !old.closed) { try { old.focus(); } catch (e) { /* not ours to focus */ } return old; }
    let w = null;
    try { w = window.open(linkFor(role), name, features); } catch (e) { w = null; }
    if (!w) { cantOpen(role); return null; }
    peers.add(w); wins[name] = w;
    try { w.focus(); } catch (e) { /* not ours to focus */ }
    return w;
  }

  /* Full screen, from F or the visible control. A browser that refuses it (a hosted frame that doesn't
     allow it, or no key press behind the request) gets a notice naming the browser's own shortcut, and
     so does one that never answers (seen in an embedded browser): full screen not started within
     FS_WAIT counts as refused. Should full screen start after all, the notice closes. */
  const FS_WAIT = 2000;
  const FS_TEXT = 'Full screen isn’t available from inside this page. Use the browser’s own: Control-Command-F on a Mac, F11 on Windows.';
  let fsAsk = null;                     // the request waiting for an answer
  function cantFullscreen() { notify(FS_TEXT); }
  function toggleFullscreen() {
    if (document.fullscreenElement) { document.exitFullscreen().catch(() => {}); return; }
    const el = document.documentElement;
    if (!document.fullscreenEnabled || !el.requestFullscreen) { cantFullscreen(); return; }
    if (fsAsk) clearTimeout(fsAsk.timer);
    const ask = fsAsk = { done: false };
    const refused = () => { if (ask.done) return; ask.done = true; clearTimeout(ask.timer); cantFullscreen(); };
    ask.timer = setTimeout(() => { if (!document.fullscreenElement) refused(); }, FS_WAIT);
    try { el.requestFullscreen().then(() => { ask.done = true; clearTimeout(ask.timer); }, refused); } catch (e) { refused(); }
  }
  document.addEventListener('fullscreenchange', () => {
    if (!document.fullscreenElement) return;
    if (fsAsk) { fsAsk.done = true; clearTimeout(fsAsk.timer); }
    if (toast.classList.contains('open') && toast.textContent === FS_TEXT) toast.classList.remove('open');
  });
  /* The print view, in a new tab. From Cmd-P or Ctrl-P (now) it opens the browser's print dialog itself
     once every live piece is drawn: this window has only the pieces near the slide on screen loaded, so
     printing it would leave the others blank. */
  function printView(now) {
    if (HOSTED) { notify('Printing to PDF works from the deck’s own folder, not from a hosted link: open index.html there and press E.'); return; }
    let w = null;
    try { w = window.open(linkFor('print') + (now ? '-now' : ''), '_blank'); } catch (e) { w = null; }
    if (!w) notify('The browser blocked the print view. Allow pop-ups for this page, then press the key again.');
  }

  /* Hosted, the keys reach the deck only once the frame has focus, which takes a click. Until then a
     line at the top says so, and the click that gives focus doesn't also move the deck. The line goes
     on the first focus, the first move from any window, or after a few seconds, so it never sits on
     the room's screen. */
  let started = false;                  // the deck has arrived where the address says
  const hint = document.createElement('div');
  hint.className = 'hint';
  function dismissHint() { hint.classList.remove('open'); }
  function dismissHeld() { if (toast.classList.contains('held')) toast.classList.remove('open', 'held'); }
  let focusedAtPress = true;
  if (HOSTED) {
    addEventListener('pointerdown', () => { focusedAtPress = document.hasFocus(); }, true);
    addEventListener('focus', dismissHint);
    addEventListener('keydown', dismissHint, true);
  }

  /* ------------------------------------------------------------------ keys */
  const help = document.createElement('div');
  help.className = 'help';
  help.innerHTML = `<dl>
    <dt>→ Space PgDn</dt><dd>Play the waiting first beat, finish a beat still playing, or move on</dd>
    <dt>← PgUp</dt><dd>Back a beat, at rest</dd>
    <dt>Click, tap</dt><dd>Next (Shift-click, or swipe right: back)</dd>
    <dt>Home End</dt><dd>First or last slide</dd>
    <dt>F</dt><dd>Fullscreen</dd>
    <dt>P</dt><dd>${OWN_LINK ? 'Presenter view, in a new tab' : HOSTED ? 'Presenter view: says how to open it in a second tab (this link with #presenter)' : 'Presenter view, in a second window'}</dd>
    <dt>O</dt><dd>${OWN_LINK ? 'Audience view, in a new tab (presenter view)' : HOSTED ? 'Audience view: says how to open it in a second tab (presenter view)' : 'Audience window, opened or brought forward (presenter view)'}</dd>
    <dt>T</dt><dd>Start or pause the clock (presenter view)</dd>
    <dt>M</dt><dd>Presenter mirror: live or still</dd>
    <dt>H</dt><dd>High contrast</dd>
    <dt>E</dt><dd>${HOSTED ? 'Print to PDF: from the deck’s own folder only' : 'Every slide, ready to print to PDF (Cmd-P or Ctrl-P opens the print dialog too)'}</dd>
    <dt>?  Esc</dt><dd>This list, open or closed</dd></dl>`;

  /* A key meant for the control on a slide that has the focus, not for the deck. Where text is typed, every
     key is the field's. A slider, a choice or a button used with the mouse or a finger gives the keys straight
     back, so the arrows still drive the talk; one reached with Tab keeps the keys that work it, for someone
     working by keyboard. A clicker's PageDown and PageUp always drive the deck. (A live piece makes the same
     choice itself before it passes a key on: pieces/placeholder.html, the protocol.) */
  const TYPED = 'textarea, input:not([type="button"], [type="submit"], [type="reset"], [type="checkbox"], [type="radio"], [type="range"], [type="file"], [type="color"], [type="image"])';
  const PICKED = 'select, input[type="radio"], input[type="range"]';
  let byPointer = false;                // the control in use was clicked or touched, not reached with Tab
  addEventListener('pointerdown', () => { byPointer = true; }, true);
  addEventListener('keydown', (e) => { if (e.key === 'Tab') byPointer = false; }, true);
  function ownKey(e) {
    const t = e.target;
    if (!t || !t.closest || !t.closest('.slide')) return false;    // the presenter's own bar never holds the keys
    if (e.key === 'PageDown' || e.key === 'PageUp') return false;
    if (t.isContentEditable || t.matches(TYPED)) return true;
    return !byPointer && (t.matches(PICKED) || (e.key === ' ' && t.matches('button, summary, input')));
  }

  function onKey(e) {
    const k = e.key;
    if (help.classList.contains('open') && (k === 'Escape' || k === '?')) { help.classList.remove('open'); return; }
    if ((e.metaKey || e.ctrlKey) && !e.altKey && !e.shiftKey && (k === 'p' || k === 'P') && ROLE !== 'print') { e.preventDefault(); printView(true); return; }
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (ownKey(e)) return;
    if (ROLE === 'print') { if (k === '?') help.classList.add('open'); return; }   // the print view only scrolls
    if (k === 'ArrowRight' || k === ' ' || k === 'PageDown') { e.preventDefault(); next(); }
    else if (k === 'ArrowLeft' || k === 'PageUp') { e.preventDefault(); prev(); }
    else if (k === 'Home') { e.preventDefault(); go(0, 1, 'rest'); }
    else if (k === 'End') { e.preventDefault(); go(LAST, beatsOf(LAST), 'rest'); }
    else if (k === 'f' || k === 'F') toggleFullscreen();
    else if ((k === 'p' || k === 'P') && ROLE === 'audience') openPresenter();
    else if ((k === 'o' || k === 'O') && ROLE === 'presenter') openAudience();
    else if (k === 'h' || k === 'H') setContrast(state.c === 'high' ? 'regular' : 'high');
    else if (k === 'e' || k === 'E') printView();
    else if (k === '?') help.classList.add('open');
    else if (k === 'Escape') help.classList.remove('open');
    else keyHooks.forEach((fn) => fn(k));
  }
  const keyHooks = [];
  addEventListener('keydown', onKey);
  const openPresenter = () => openWindow('presenter', 'deck-presenter', 'width=1280,height=800');
  const openAudience = () => openWindow('audience', 'deck-audience', 'width=1280,height=720');

  /* ------------------------------------------------------------------ print */
  const piecesReady = new Set();
  function layOutForPrint(stage) {
    document.body.classList.add('printing');
    said.hidden = true;                 // a fixed element adds a page
    stage.sections.forEach((sec, k) => {
      stage.loadPieces(k);
      stage.setBeat(sec, printBeatOf(k), false);
      stage.pieceStep(k, printBeatOf(k), 'rest');
    });
  }
  function restoreFromPrint(stage) {
    document.body.classList.remove('printing');
    said.hidden = false;
    stage.i = null;
    go(state.i, state.b, state.mode === 'start' ? 'start' : 'rest', { remote: true, move: false, play: state.play, fin: state.fin });
  }

  /* ------------------------------------------------------------------ the views */
  const hash = (location.hash.match(ADDRESS) || []);
  const startI = clamp((+hash[2] || 1) - 1, 0, LAST);
  const startB = +hash[3] || 1;
  if (matchMedia('(prefers-contrast: more)').matches) document.documentElement.dataset.contrast = state.c = 'high';

  /* The presenter's clock, for this deck in this tab. Leaving the presenter view ends it: a window opened
     from a tab starts with a copy of what that tab kept, so an old clock must not be there to copy. */
  const CLOCK_KEY = 'deck-clock:' + (HOSTED ? '' : location.pathname + ':') + (DECK.title || 'deck');
  if (ROLE !== 'presenter') { try { sessionStorage.removeItem(CLOCK_KEY); } catch (e) { /* storage blocked */ } }

  if (ROLE === 'print') {
    const stage = new Stage(document.body);
    stages.push(stage);
    document.body.append(help, toast);
    layOutForPrint(stage);
    if (HOSTED) notify('Printing to PDF works from the deck’s own folder, not from a hosted link. This page shows every slide at its print beat.');
    const expected = SLIDES.filter((s) => s.piece).length;
    const started = Date.now();
    const now = /^#print-now/.test(location.hash) && !HOSTED;      // opened by Cmd-P or Ctrl-P
    if (now) history.replaceState(null, '', '#print');             // once: a reload doesn't open the dialog again
    (function wait() {
      if (piecesReady.size >= expected || Date.now() - started > 4000) {
        setTimeout(() => {
          window.__printReady = true;
          document.title = 'PRINT-READY · ' + (DECK.title || 'deck');
          const blank = expected - piecesReady.size;
          if (blank > 0) notify(`${blank} live piece${blank > 1 ? 's' : ''} did not say ${blank > 1 ? 'they were' : 'it was'} ready, so ${blank > 1 ? 'they' : 'it'} may print blank. Look down the page, then print it with Cmd-P or Ctrl-P.`, { hold: true });
          else if (now) window.print();
        }, 300);
      } else setTimeout(wait, 100);
    })();
  }

  if (ROLE === 'audience') {
    const stage = new Stage(document.body, { pips: true });
    stages.push(stage);
    document.body.append(help, toast, said);
    const OWN_CLICKS = 'a, button, input, select, textarea, [data-no-advance]';   // these keep their own clicks and swipes
    /* a touch screen: a tap is a click (next); a swipe to the right goes back, to the left moves on.
       Not while the page is zoomed in, when a drag moves the view, nor with a second finger down, nor on
       something wider than its box, such as a wide table, which the drag scrolls. */
    let touch = null;
    const scrollsSideways = (el) => {
      for (let x = el; x && x !== stage.el; x = x.parentElement) if (x.scrollWidth > x.clientWidth + 1 && /auto|scroll/.test(getComputedStyle(x).overflowX)) return true;
      return false;
    };
    stage.el.addEventListener('touchstart', (e) => {
      const zoomed = window.visualViewport && visualViewport.scale > 1.05;
      const t = e.touches[0];
      touch = e.touches.length === 1 && !zoomed && !e.target.closest(OWN_CLICKS) && !scrollsSideways(e.target) ? { x: t.clientX, y: t.clientY, at: Date.now() } : null;
    }, { passive: true });
    stage.el.addEventListener('touchcancel', () => { touch = null; });
    stage.el.addEventListener('touchend', (e) => {
      const from = touch, t = e.changedTouches[0];
      touch = null;
      if (!from || Date.now() - from.at > 800) return;
      const dx = t.clientX - from.x, dy = t.clientY - from.y;
      if (Math.abs(dx) < 50 || Math.abs(dx) < 1.5 * Math.abs(dy)) return;
      if (e.cancelable) e.preventDefault();                        // no click after it
      if (dx > 0) prev(); else next();
    });
    stage.el.addEventListener('click', (e) => {
      if (e.target.closest(OWN_CLICKS)) return;
      if (!focusedAtPress) { focusedAtPress = true; dismissHint(); return; }   // hosted: this click gave the keys focus
      if (e.shiftKey) prev(); else next();
    });
    /* hosted: full screen and the presenter view as visible controls, shown while the pointer moves; with
       the deck's own link known, Presenter view is a real link to it, and P clicks that same link */
    if (HOSTED) {
      const bar = document.createElement('div');
      bar.className = 'controls';
      bar.innerHTML = (OWN_LINK ? '<a target="_blank" data-do="presenter">Presenter view</a>'
        : '<button type="button" data-do="presenter">Presenter view</button>') +
        '<button type="button" data-do="fullscreen">Full screen</button>';
      if (OWN_LINK) useAsTabLink('presenter', bar.querySelector('a'));
      bar.addEventListener('click', (e) => {
        const b = e.target.closest('a, button');
        if (!b) return;
        if (b.dataset.do === 'fullscreen') toggleFullscreen();
        if (b.dataset.do === 'presenter' && b.tagName === 'BUTTON') openPresenter();   // the link opens itself
        b.blur();
      });
      document.body.appendChild(bar);
      const label = () => { bar.querySelector('[data-do="fullscreen"]').textContent = document.fullscreenElement ? 'Exit full screen' : 'Full screen'; };
      document.addEventListener('fullscreenchange', label);
    }
    let idle;
    const wake = () => {
      document.body.classList.remove('idle');
      clearTimeout(idle);
      idle = setTimeout(() => document.body.classList.add('idle'), 2000);
    };
    addEventListener('mousemove', wake);
    if (HOSTED) wake();                 // the hosted controls fade on their own if the pointer never moves
    /* printed from the browser's own menu, which the deck can't catch in time to load every live piece:
       it says so, rather than leave blank frames in the PDF unexplained */
    let blankPieces = false;
    addEventListener('beforeprint', () => {
      blankPieces = piecesReady.size < SLIDES.filter((s) => s.piece).length;
      layOutForPrint(stage);
    });
    addEventListener('afterprint', () => {
      restoreFromPrint(stage);
      if (blankPieces && !HOSTED) notify('Some live pieces had not loaded, so they print blank from here. Press Cmd-P or Ctrl-P, or E, to print every one.');
    });
    /* drawing detection: stamp each frame; the first frame after a gap sends the position at once */
    (function frame() {
      const now = Date.now();
      const gap = now - lastFrame > QUIET_MS;
      lastFrame = now;
      if (gap) share();
      requestAnimationFrame(frame);
    })();
    /* tell the presenter as soon as a beat starts or stops moving, so a press decides on this screen */
    let wasLive = false, toldPlay = 0;
    setInterval(() => {
      const live = stage.playing();
      if (live !== wasLive || state.play !== toldPlay) {
        wasLive = live; toldPlay = state.play;
        send('live', Object.assign({ state: Object.assign({}, state) }, report()));
      }
    }, 100);
    addEventListener('pagehide', () => send('bye'));
  }

  if (ROLE === 'presenter') {
    document.body.classList.add('presenter');
    document.title = 'Presenter · ' + (DECK.title || 'deck');
    const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
    const titleOf = (k) => titles[k];
    const pv = document.createElement('div');
    pv.className = 'pv';
    pv.innerHTML = `
      <div class="pv-bar">
        <select class="jump" aria-label="Jump to a slide">${SLIDES.map((s, k) =>
          `<option value="${k}">${k + 1} · ${esc(titleOf(k))}</option>`).join('')}</select>
        <span class="where"></span>
        <span class="chip" title=""></span>
        <span class="clock" title="T starts or pauses it"></span>
        <span class="slide-time" title="Time on this slide"></span>
        <span class="drift" title="Against the planned minutes, paced by the notes"></span>
        <button data-do="reset" title="Set the clock back to zero">Reset clock</button>
        <button data-do="prev">Back</button>
        <button data-do="next" class="press">Next</button>
        <button data-do="mirror"></button>
        <button data-do="audience">Audience window</button>
        <button data-do="exit">Exit presenter</button>
      </div>
      <div class="pv-now"><span class="pv-label">Now</span></div>
      <div class="pv-side">
        <div class="pv-next"><span class="pv-label">Next press</span></div>
        <div class="pv-upnext"></div>
        <div class="pv-notes"></div>
      </div>`;
    document.body.append(pv, help, toast, said);
    const now = new Stage(pv.querySelector('.pv-now'));
    now.snap = true;                    // the presenter's slide cuts between slides; the room has the move
    const nextStage = new Stage(pv.querySelector('.pv-next'), { live: false });
    stages.push(now);
    const end = document.createElement('div');
    end.className = 'pv-end';
    end.textContent = 'End of deck';
    pv.querySelector('.pv-next').appendChild(end);
    const $ = (sel) => pv.querySelector(sel);

    /* the mirror: live plays each beat here too (the default); still shows each beat at rest and
       pauses live pieces, so a heavy slide costs the room nothing */
    let still = false;
    try { still = sessionStorage.getItem('deck-mirror') === 'still'; } catch (e) { /* storage blocked */ }
    const setMirror = (v) => {
      still = v; now.still = v;
      $('[data-do="mirror"]').textContent = v ? 'Mirror: still' : 'Mirror: live';
      try { sessionStorage.setItem('deck-mirror', v ? 'still' : 'live'); } catch (e) { /* storage blocked */ }
      if (now.i !== null) { now.show(state.i, state.b, state.mode === 'start' ? 'start' : 'rest'); now.quietOthers(now.sections[now.i]); }
    };
    setMirror(still);

    /* the clock: starts with the first beat played, and is reset by hand only on a second click. It is kept in this
       tab alone, so a reload keeps it and a presenter view opened anew starts at zero, whatever a rehearsal
       or another deck left. seen is when this view last ran: a tab the browser brings back long after
       (reopened, or restored with yesterday's windows) starts at zero too. */
    let clock = { start: 0, paused: 0, held: 0, base: 0 };       // base: the notes' words before the beat it started on
    try {
      const kept = JSON.parse(sessionStorage.getItem(CLOCK_KEY));
      if (kept && Date.now() - kept.seen < 10 * 60000) clock = kept;
    } catch (e) { /* none */ }
    const saveClock = () => { clock.seen = Date.now(); try { sessionStorage.setItem(CLOCK_KEY, JSON.stringify(clock)); } catch (e) { /* blocked */ } };
    setInterval(saveClock, 5000);
    addEventListener('pagehide', saveClock);
    const elapsed = () => !clock.start ? 0 : ((clock.paused || Date.now()) - clock.start - clock.held);
    const startClock = () => { clock.start = Date.now(); clock.base = wordsBefore(state.i, state.b); saveClock(); };
    const toggleClock = () => {
      if (!clock.start) startClock();
      else if (clock.paused) { clock.held += Date.now() - clock.paused; clock.paused = 0; }
      else clock.paused = Date.now();
      saveClock();
    };
    let resetArmed = 0;
    const resetClock = () => {
      const btn = $('[data-do="reset"]');
      if (Date.now() - resetArmed > 3000) {
        resetArmed = Date.now();
        btn.textContent = 'Reset? Click again';
        setTimeout(() => { if (Date.now() - resetArmed >= 3000) btn.textContent = 'Reset clock'; }, 3100);
        return;
      }
      resetArmed = 0;
      clock = { start: 0, paused: 0, held: 0, base: 0 };
      saveClock();
      btn.textContent = 'Reset clock';
    };

    /* pacing: the notes say how far through the talk a beat is, by words spoken */
    const wordsIn = (t) => String(t || '').split(/\s+/).filter(Boolean).length;
    const beatWords = SLIDES.map((s, k) => Array.from({ length: beatsOf(k) }, (_, j) =>
      DECK.notes === 'slide' ? (j === 0 ? wordsIn(s.note) : 0) : wordsIn(noteFor(k, j + 1))));
    const totalWords = beatWords.flat().reduce((a, n) => a + n, 0);
    const wordsBefore = (i, b) => beatWords.slice(0, i).flat().reduce((a, n) => a + n, 0) +
      beatWords[i].slice(0, b - 1).reduce((a, n) => a + n, 0);

    const mmss = (t) => { const s = Math.floor(Math.abs(t) / 1000); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
    let slideSince = Date.now(), slideShown = -1;

    /* the room chip: in step, out of step (after 1.5 s of disagreement), not drawing, or gone */
    function roomChip() {
      const chip = $('.chip');
      let text, kind, tip = '';
      if (!room.heard && !room.bye) { text = 'No audience window'; kind = 'none'; }
      else if (room.bye || Date.now() - room.heard > 3000) { text = 'Audience window gone'; kind = 'bad'; tip = 'Press O to open it again.'; }
      else if (room.quiet) {
        text = 'Audience not drawing'; kind = 'bad';
        tip = 'The audience window has the right slide but is not drawing it, so a screen share of it is frozen. ' +
          'Bring it into view on its screen. On a Mac, open the deck with present.sh to keep it drawing.';
      } else {
        const agrees = room.i === state.i && room.b === state.b;
        if (agrees) room.offSince = 0; else if (!room.offSince) room.offSince = Date.now();
        if (agrees || Date.now() - room.offSince < 1500) { text = 'Audience in step'; kind = 'ok'; }
        else { text = `Audience on ${room.i + 1}.${room.b}`; kind = 'warn'; }
      }
      chip.textContent = text;
      chip.className = 'chip ' + kind;
      chip.title = tip;
    }

    setInterval(() => {
      const t = elapsed(), plan = (DECK.minutes || 0) * 60000;
      const el = $('.clock');
      el.textContent = mmss(t) + (plan ? ' / ' + mmss(plan) : '') + (clock.paused ? ' paused' : '');
      el.classList.toggle('over', plan > 0 && t > plan);
      $('.slide-time').textContent = 'This slide ' + mmss(Date.now() - slideSince);
      const drift = $('.drift');
      if (plan && totalWords && clock.start) {
        /* from the beat the clock started on, so a presenter view opened again mid-talk isn't told it is
           minutes ahead of a clock that began at zero there */
        const d = t - plan * (wordsBefore(state.i, state.b) - (clock.base || 0)) / totalWords;
        drift.textContent = Math.abs(d) < 30000 ? 'On pace' : mmss(d) + (d > 0 ? ' behind' : ' ahead');
        drift.className = 'drift ' + (Math.abs(d) < 30000 ? 'ok' : d > 0 ? 'warn' : 'ok');
      } else drift.textContent = '';
      const will = pressWill();
      $('.press').textContent = will === 'play' ? 'Play' : will === 'finish' ? 'Finish' : 'Next';
      roomChip();
    }, 250);

    keyHooks.push((k) => {
      if (k === 't' || k === 'T') toggleClock();
      if (k === 'm' || k === 'M') setMirror(!still);
    });
    function exitPresenter() {
      if (window.opener && !window.opener.closed) { window.opener.focus(); window.close(); }
      else goTo(linkFor('audience'));
    }
    pv.addEventListener('click', (e) => {
      const b = e.target.closest('button');
      const li = e.target.closest('.pv-notes li[data-beat]');
      if (li) { go(state.i, +li.dataset.beat, 'rest'); return; }
      if (!b) return;
      const act = b.dataset.do;
      if (act === 'prev') prev();
      if (act === 'next') next();
      if (act === 'mirror') setMirror(!still);
      if (act === 'audience') openAudience();
      if (act === 'reset') resetClock();
      if (act === 'exit') exitPresenter();
      b.blur();
    });
    $('.jump').addEventListener('change', (e) => { go(+e.target.value, 1, 'rest'); e.target.blur(); });

    /* the notes: every beat of this slide, the current one marked, sized to fit the panel */
    function fitNotes() {
      const box = $('.pv-notes');
      let size = 24;
      box.style.fontSize = size + 'px';
      while (box.scrollHeight > box.clientHeight && size > 15) box.style.fontSize = (--size) + 'px';
    }
    onMove = () => {
      /* the first beat played starts the clock; arriving where the room stands, or a jump at rest, doesn't:
         a view opened after a rehearsal, with the room still on the last slide, waits for the talk */
      if (!clock.start && state.at && state.mode === 'play') startClock();
      if (state.i !== slideShown) { slideShown = state.i; slideSince = Date.now(); }
      const n = beatsOf(state.i);
      $('.where').textContent = `Slide ${state.i + 1} of ${LAST + 1} · Beat ${state.b} of ${n}`;
      $('.jump').value = String(state.i);
      let ni = state.i, nb = state.b + 1;
      if (state.mode === 'start') nb = state.b;
      if (nb > n) { ni = state.i + 1; nb = 1; }
      const atEnd = ni > LAST;
      end.style.display = atEnd ? 'grid' : 'none';
      /* past the last beat there is no next slide: the end card, and no preview at all (hiding the
         stage alone isn't enough, since the slide it last showed keeps its own visibility) */
      nextStage.el.style.display = atEnd ? 'none' : '';
      if (!atEnd) nextStage.show(ni, nb, 'rest');
      $('.pv-upnext').textContent = atEnd ? 'Up next: the end' :
        ni !== state.i ? `Up next: slide ${ni + 1}, ${titleOf(ni)}` : `Up next: beat ${nb} of ${n}`;
      const box = $('.pv-notes');
      if (DECK.notes === 'slide') {
        const t = noteFor(state.i, 1);
        box.innerHTML = t ? esc(t) : '<i>No note for this slide.</i>';
      } else {
        box.innerHTML = '<ol>' + Array.from({ length: n }, (_, j) => {
          const t = noteFor(state.i, j + 1);
          const cls = j + 1 === state.b ? (state.mode === 'start' ? 'waiting' : 'now') : j + 1 < state.b ? 'past' : '';
          return `<li data-beat="${j + 1}" class="${cls}" title="Show beat ${j + 1}">${t ? esc(t) : '<i>No note for this beat.</i>'}</li>`;
        }).join('') + '</ol>';
        if (ni !== state.i && !atEnd && noteFor(ni, 1)) {
          box.insertAdjacentHTML('beforeend', `<div class="then"><b>Next slide</b>${esc(noteFor(ni, 1))}</div>`);
        }
      }
      fitNotes();
      showNow();
    };
    /* the current note's first line in view on every move: the panel starts from its top, and when the
       current note isn't wholly in view it scrolls to put that note's first line at the top. (The panel
       keeps its scroll when its notes are redrawn, and scrollIntoView 'nearest' does nothing for a note
       taller than the panel that is partly in view.) */
    function showNow() {
      const box = $('.pv-notes');
      box.scrollTop = 0;
      const cur = box.querySelector('li.now, li.waiting');
      if (!cur) return;
      const top = cur.getBoundingClientRect().top - box.getBoundingClientRect().top - box.clientTop;
      const pad = parseFloat(getComputedStyle(box).paddingTop) || 0;
      if (top + cur.offsetHeight > box.clientHeight - pad) box.scrollTop = top - pad;
    }
    addEventListener('resize', () => { fitNotes(); showNow(); });
  }

  /* ------------------------------------------------------------------ start */
  if (ROLE !== 'print') {
    /* only the deck's start waits: slide 1, beat 1 shows its first frame until the first press */
    go(startI, startB, startI === 0 && startB === 1 ? 'start' : 'rest', { remote: true, move: false, play: 0 });
    joined = false;
    state.at = 0;
    started = true;
    send('hello');                                                 // a window already running wins
    setInterval(share, 1000);
    addEventListener('hashchange', () => {
      if (roleIn(location.hash) !== ROLE) { location.reload(); return; }   // a new view: #presenter typed in
      const m = location.hash.match(ADDRESS);
      if (m && m[2] && (+m[2] - 1 !== state.i || (+m[3] || 1) !== state.b)) go(+m[2] - 1, +m[3] || 1, 'rest', { move: false });
    });
    /* hosted: until the frame has focus, a line at the top says a click gives the keys focus */
    if (HOSTED) {
      hint.textContent = ROLE === 'presenter' ? 'Click here once, then the keys work.' : 'Click the slide once, then the keys work.';
      document.body.appendChild(hint);
      if (!document.hasFocus()) {
        hint.classList.add('open');
        setTimeout(dismissHint, 10000);
      }
    }
  }

  window.deck = {
    next, prev,
    go: (n, b, mode) => go(n - 1, b || 1, mode || 'rest'),
    get state() { return Object.assign({}, state); },
    get room() { return Object.assign({}, room); },
    get stage() { return stages[0]; },
    pressWill,
  };
  window.__deckReady = true;
})();
