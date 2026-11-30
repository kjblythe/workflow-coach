/* Study 4, "Quiet summary": the decisions slide approved on 2026-11-27, ported into the deck starter
   for its craft warnings to measure. It keeps what the warnings read, nothing else: every word on the
   slide, and when each thing starts moving and stops, taken from the study's own timeline (T.build,
   T.lit, T.print, the notes at 5 s). Each group of marks (a picture's build, its lit subset) moves as
   one block from its first mark's start to its last mark's end, so totals and ordering match; the
   pictures themselves are not drawn. Words: 124, the same count the study renders. */
const at = (cls, start, dur) => `[data-slide="decisions"] .${cls}.enter { animation-delay: ${start}ms !important; animation-duration: ${dur}ms !important; }`;
const mark = (cls) => `<i class="m ${cls}" data-in="fade"></i>`;
window.DECK = {
  title: 'Craft fixture: study 4',
  minutes: 1,
  notes: 'slide',
  slides: [{
    id: 'decisions',
    note: `Four decisions.`,
    html: `
      <p class="t kicker" data-in="rise">For decision tonight</p>
      <h1 class="t title" data-in="rise">Four decisions, and what we propose</h1>
      <p class="t lead" data-in="rise">Three we recommend tonight, Saturdays after staff consultation. The fourth needs the board to choose a combination before the Council’s February budget.</p>
      ${mark('pool')}${mark('p1b')}${mark('p2b')}${mark('p3b')}${mark('p4b')}${mark('p1l')}${mark('p2l')}${mark('p3l')}
      <svg viewBox="0 0 1200 200" width="1200" height="200">
        <text class="h1" data-in="fade" x="0" y="20">Weekday afternoons</text><text class="h1" data-in="fade" x="260" y="20">Sat</text>
        <text class="h2" data-in="fade" x="300" y="20">A full year at all three sites: 144</text>
        <text class="h3" data-in="fade" x="600" y="20">This year’s budget, one spine = £10,000</text>
        <text class="h3b" data-in="fade" x="600" y="140">Licences</text><text class="h3b" data-in="fade" x="700" y="140">Stock</text><text class="h3b" data-in="fade" x="800" y="140">Programmes</text>
        <text class="h4" data-in="fade" x="900" y="20">Nine costed options</text>
        <text class="h4g" data-in="fade" x="1150" y="20">gap</text>
        <text class="v4" data-in="fade" x="1000" y="50">£118,000</text>
      </svg>
      <div class="row">
        <p class="t c1" data-in="fade">1 · Saturdays</p><p class="t c1" data-in="fade">Swap an afternoon to Saturday</p>
        <p class="t c2" data-in="fade">2 · Late Lab</p><p class="t c2" data-in="fade">72 sessions a year, about £36,000</p>
        <p class="t c3" data-in="fade">3 · Growth money</p><p class="t c3" data-in="fade">Licences first: e‑loans up 22%</p>
        <p class="t c4" data-in="fade">4 · The 2027/28 gap</p><p class="t c4" data-in="fade">No single option closes £323,080</p>
      </div>
      <div class="notes source" data-in="rise">
        <p>The gap is Finance’s base case, £287,080, plus £36,000 for Late Lab. Bars to scale.</p>
        <p>Proposals from the Chief Executive’s paper to the board, 9 December 2026; costs from Finance’s budget summary draft 2.</p>
      </div>
      <p class="num">9</p>`,
    css: [
      '[data-slide="decisions"] { font-size: 16px; } [data-slide="decisions"] .m { display: block; width: 8px; height: 8px; }',
      at('kicker', 0, 560), at('title', 80, 560), at('lead', 260, 560),
      at('pool', 600, 1400),
      at('p1b', 700, 750), at('p2b', 1000, 718), at('p3b', 1300, 668), at('p4b', 1600, 1740),
      at('p1l', 2700, 740), at('p2l', 3400, 524), at('p3l', 4100, 568),
      at('h1', 700, 500), at('h2', 1000, 500), at('h3', 1300, 500), at('h3b', 1600, 500), at('h4', 1600, 500), at('h4g', 1600, 420), at('v4', 4800, 420),
      at('c1', 2950, 420), at('c2', 3650, 420), at('c3', 4350, 420), at('c4', 4800, 420),
      at('notes', 5000, 560),
    ].join('\n'),
  }],
};
