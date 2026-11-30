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

   The three slides below show the layouts and the motion blocks, and a quiet slide: one claim as the
   headline, one visual whose marks count something real, one lit subset, motion that builds and then
   lands (a few seconds a slide, presses added up), no caption narrating a beat, and a source line.
   Their figures are samples. Replace the slides with the deck's own. */

/* Marks drawn from data: one dot per person, in columns, quiet until the slide lights its subset. */
const WEEKS = [9, 11, 12, 14, 13, 18, 16, 15];   // sample figures: people at each week's session
const column = (n, w) => Array.from({ length: n }, (_, k) =>
  `<circle cx="${40 + w * 76}" cy="${452 - k * 24}" r="9"/>`).join('');

window.DECK = {
  title: 'Interactive deck starter',
  minutes: 3,          // the planned length; checks/run.py compares the notes against it
  notes: 'beat',       // 'beat': a note per beat · 'slide': one note per slide

  slides: [
    {
      id: 'one-claim',
      layout: 'stat',
      html: `
        <h1 class="title" data-in="rise">18 of 48 people came back for a second week</h1>
        <p class="stat" data-beat="2" data-in="fade"><b class="num" data-count>18</b><span class="what">came back</span></p>
        <div class="dots" data-stagger data-in="fade" style="--cols: 12; --dot: 34px; --dot-gap: 20px; --stagger: 12ms">
          ${Array.from({ length: 48 }, (_, k) => `<i${k < 18 ? ' class="lit"' : ''}></i>`).join('')}
        </div>
        <p class="source">Sample figures, one dot per person. Replace them with the deck's own.</p>`,
      css: `
        [data-slide="one-claim"] .stat { grid-row: 2; }
        [data-slide="one-claim"] .dots { grid-row: 2; }
        /* change in place: at beat 2 the 18 light; everything else stays quiet */
        [data-slide="one-claim"].at-2 .dots .lit { background: var(--accent); }`,
      beats: [
        { note: `A stat slide. The headline is the finding as a plain sentence, and one visual proves it: forty-eight dots, one per person, all quiet. They arrive one after another because their parent carries data-stagger.` },
        { note: `One press lights the eighteen who came back, a change in place under this slide's .at-2 class, and the number counts up to the text written in the slide. Nothing else moves, and no caption tells the room what just happened: the marks show it.` },
      ],
    },

    {
      id: 'build-up-list',
      layout: 'split',
      html: `
        <div class="words">
          <h1 class="title" data-in="rise">Three things brought people back</h1>
          <ol class="list" data-build>
            <li>A Saturday session</li>
            <li>A named host</li>
            <li>A reminder the day before</li>
          </ol>
        </div>
        <div data-piece></div>
        <p class="source">Sample figures. A live piece shows a working page; this one is a placeholder.</p>`,
      piece: { src: 'pieces/placeholder.html', frame: 'window', steps: 3 },
      beats: [
        { note: `A split slide: words on the left, a live page on the right. The list carries data-build, so its first item arrives with the slide. Each item is a short label, not a sentence about what moved.` },
        { note: `The same press adds the second item and steps the live piece, so the words and the picture arrive together.` },
        { note: `The third item arrives and the first two step back. In print every item shows at full strength, since a page has no newest line.` },
      ],
    },

    {
      id: 'draw-and-change',
      layout: 'split',
      html: `
        <div class="words">
          <h1 class="title" data-in="rise">Week 6 was the busiest</h1>
        </div>
        <svg class="weeks" viewBox="0 0 640 520" aria-label="Eight weeks, one dot per person at each week's session; week 6, with 18, is lit.">
          <line class="axis" data-in="draw" x1="10" x2="630" y1="478" y2="478"/>
          <g data-stagger data-in="fade">
            ${WEEKS.map((n, w) => `<g class="wk${w === 5 ? ' peak' : ''}">${column(n, w)}</g>`).join('')}
            <g class="labels">${WEEKS.map((n, w) => `<text x="${40 + w * 76}" y="512">${w + 1}</text>`).join('')}</g>
          </g>
          <text class="value" data-beat="2" data-in="fade" x="420" y="${452 - 18 * 24}">18</text>
        </svg>
        <p class="source">Sample figures: one dot per person at each week's session, weeks 1 to 8.</p>`,
      css: `
        [data-slide="draw-and-change"] .weeks { display: block; width: 100%; height: auto; overflow: visible; --stagger: 50ms; }
        [data-slide="draw-and-change"] .axis { stroke: var(--faint); stroke-width: 2; }
        [data-slide="draw-and-change"] .wk circle { fill: var(--quiet); transition: fill var(--change) var(--ease-settle); }
        [data-slide="draw-and-change"] .labels text { font-size: 20px; fill: var(--muted); text-anchor: middle; }
        [data-slide="draw-and-change"] .value { font-size: 44px; font-weight: 650; fill: var(--ink); text-anchor: middle; }
        /* change in place: at beat 2 week 6 lights, and its count appears above it */
        [data-slide="draw-and-change"].at-2 .peak circle { fill: var(--accent); }`,
      beats: [
        { note: `A chart slide. The baseline draws on with data-in set to draw, then each week's column of dots arrives in reading order. One dot is one person, so the room can count it.` },
        { note: `One press lights week six and shows its count, eighteen. The styles live under this slide's .at-2 class. Press the left arrow to see the first beat at rest, without a replay; the PDF shows this last beat.` },
      ],
    },
  ],
};
