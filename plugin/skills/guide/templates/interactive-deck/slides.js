/* slides.js: the spine. The deck is data: settings, then one entry per slide, in order.

   A slide:
     id         unique, lowercase-with-dashes; the checks and the PDF use it
     layout     optional; a shared layout from deck.css: 'title' | 'stat' | 'split' | 'list' (or one
                you add there as .layout-<name>). Style a kind of slide once; every slide of it follows
     html       the slide's markup, with the motion attributes (README, "Motion"):
                  data-beat="k"      appears at beat k
                  data-in="rise"     its entrance: rise | fade | reveal | reveal-up | scale | draw | none
                  data-stagger       on a parent: its children enter one after another
                  data-build="k"     on a list: one item per beat from beat k; earlier items dim
                  data-count         a number that counts up to its own text on its beat
     css        optional; what only this slide has. Start each rule with [data-slide="<id>"].
                A change in place goes under the slide's .at-k class: [data-slide="<id>"].at-2 .bar
     beats      one entry per press the slide takes, in order. beats[0] is what shows on arrival
                each beat: { note: `what to say while this beat is on screen` }
                notes go in backticks, so an apostrophe in one can't break the deck
     note       one note for the whole slide (when DECK.notes is 'slide')
     printBeat  optional; the beat the PDF shows (default: the last)
     piece      optional; a live page in a frame, stepped by the deck (README, "A live piece")
                { src, frame: 'window' | 'device', steps }  and a <div data-piece></div> in html

   The three slides below show the layouts and the motion blocks. Replace them with the deck's own. */

window.DECK = {
  title: 'Interactive deck starter',
  minutes: 3,          // the planned length; checks/run.py compares the notes against it
  notes: 'beat',       // 'beat': a note per beat · 'slide': one note per slide

  slides: [
    {
      id: 'motion-set-once',
      layout: 'stat',
      html: `
        <header data-stagger>
          <p class="kicker">Interactive deck starter</p>
          <h1 class="title">Motion is set once, for the whole deck</h1>
        </header>
        <ul class="stats" data-stagger data-beat="2">
          <li class="stat"><b class="num" data-count>6</b><p>motion blocks, each one attribute on an element</p></li>
          <li class="stat"><b class="num" data-count>1,600</b><p>pixels wide, authored once and scaled to any screen</p></li>
          <li class="stat"><b class="num" data-count>100%</b><p>of beats end on their rest frame, going back and in print</p></li>
        </ul>
        <p class="foot" data-beat="3" data-in="reveal">Tune every entrance in one place: the motion tokens at the top of deck.css.</p>`,
      beats: [
        { note: `This is a stat slide: one shared layout, styled once in deck.css. The kicker and title arrive one after another because their parent carries data-stagger.` },
        { note: `One press brings in three tiles, staggered, and each number counts up to the text written in the slide. Commas and percent signs are kept, and a press mid-count lands it.` },
        { note: `The last line wipes in from the left with data-in set to reveal. Every timing here comes from the tokens, so changing the look changes every slide together.` },
      ],
    },

    {
      id: 'build-up-list',
      layout: 'split',
      html: `
        <div class="words">
          <header data-stagger>
            <p class="kicker">Build-up list</p>
            <h1 class="title">Each press adds one line</h1>
          </header>
          <ol class="list" data-build>
            <li>Put data-build on a list. Its first item shows on arrival.</li>
            <li>Each press adds the next item and steps the live piece.</li>
            <li>Earlier items step back, so the room reads the newest.</li>
          </ol>
        </div>
        <div data-piece></div>`,
      piece: { src: 'pieces/placeholder.html', frame: 'window', steps: 3 },
      beats: [
        { note: `A split slide: words on the left, a live page on the right. The list carries data-build, so its first item arrives with the slide.` },
        { note: `The same press adds the second item and steps the piece. The words and the picture always arrive together.` },
        { note: `The third item arrives and the first two step back. In print every item shows at full strength, since a page has no newest line.` },
      ],
    },

    {
      id: 'draw-and-change',
      layout: 'split',
      html: `
        <div class="words">
          <header data-stagger>
            <p class="kicker">Draw and change in place</p>
            <h1 class="title">A chart draws, then changes in place</h1>
            <p class="lead">The line draws on arrival. The next press moves the marker, swaps the value and grows the bar.</p>
          </header>
          <p class="caption" data-beat="3" data-in="reveal">Going back shows each beat at rest. The PDF shows the last.</p>
        </div>
        <figure class="card chart">
          <figcaption class="head">
            <span class="name">Sample series</span>
            <span class="readout"><b class="v v1">32</b><b class="v v2">71</b></span>
          </figcaption>
          <svg viewBox="0 0 640 300" aria-hidden="true" data-stagger>
            <g class="grid" data-in="none"><line x1="0" x2="640" y1="280" y2="280"/><line x1="0" x2="640" y1="176" y2="176"/><line x1="0" x2="640" y1="72" y2="72"/></g>
            <path class="line" data-in="draw" d="M20 233 L120 207 L220 197 L320 155 L420 137 L520 95 L620 72"/>
            <g class="marker" data-in="fade"><line x1="220" x2="220" y1="197" y2="280"/><circle cx="220" cy="197" r="10"/></g>
          </svg>
          <div class="meter"><i></i></div>
        </figure>`,
      css: `
        [data-slide="draw-and-change"] .chart { margin: 0; padding: 36px 40px 44px; }
        [data-slide="draw-and-change"] .head { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 18px; }
        [data-slide="draw-and-change"] .name { font: 500 var(--size-label) var(--font-mono); letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
        [data-slide="draw-and-change"] svg { display: block; width: 100%; height: auto; overflow: visible; --stagger: 380ms; }
        [data-slide="draw-and-change"] .grid line { stroke: var(--faint); stroke-width: 2; }
        [data-slide="draw-and-change"] .line { fill: none; stroke: var(--ink); stroke-width: 5; stroke-linecap: round; stroke-linejoin: round; }
        [data-slide="draw-and-change"] .marker line { stroke: var(--accent); stroke-width: 3; }
        [data-slide="draw-and-change"] .marker circle { fill: var(--accent); stroke: var(--surface); stroke-width: 5; }
        [data-slide="draw-and-change"] .meter { height: 16px; margin-top: 28px; border-radius: 8px; background: var(--ground); overflow: hidden; }
        [data-slide="draw-and-change"] .meter i { display: block; height: 100%; background: var(--accent); transform-origin: left; transform: scaleX(.32); }

        /* change in place: the resting style of each state, with a transition on the element.
           The highlight moves, the value swaps, the bar grows: transform and opacity only. */
        [data-slide="draw-and-change"] .marker { transition: transform var(--change) var(--ease-settle); }
        [data-slide="draw-and-change"] .readout { display: grid; overflow: hidden; padding: .06em 0; font-size: 64px; font-weight: 650; letter-spacing: -.02em; line-height: 1; font-variant-numeric: tabular-nums; }
        [data-slide="draw-and-change"] .readout .v { grid-area: 1 / 1; text-align: right; transition: opacity var(--change) var(--ease-settle), translate var(--change) var(--ease-settle); }
        [data-slide="draw-and-change"] .readout .v2 { opacity: 0; translate: 0 110%; }
        [data-slide="draw-and-change"] .meter i { transition: transform var(--change) var(--ease-settle); }
        [data-slide="draw-and-change"].at-2 .marker { transform: translate(300px, -102px); }
        [data-slide="draw-and-change"].at-2 .readout .v1 { opacity: 0; translate: 0 -110%; }
        [data-slide="draw-and-change"].at-2 .readout .v2 { opacity: 1; translate: 0 0; }
        [data-slide="draw-and-change"].at-2 .meter i { transform: scaleX(.71); }`,
      beats: [
        { note: `A split slide with a chart. The parts of the chart carry data-stagger: the gridlines show, the line draws on with data-in set to draw, and the marker fades in at the third point.` },
        { note: `One press changes the chart in place: the marker moves to the sixth point, the value swaps from 32 to 71, and the bar grows. The styles live under this slide's .at-2 class.` },
        { note: `One more line wipes in. Press the left arrow to see beat 2 at rest, without a replay; the PDF shows this last beat.` },
      ],
    },
  ],
};
