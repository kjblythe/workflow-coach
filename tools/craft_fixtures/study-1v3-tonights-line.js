/* Study 1v3, "Tonight's line": a rejected round of the same decisions slide, ported into the deck
   starter for its craft warnings to measure. It keeps what the warnings read, nothing else: every word
   on the slide, and when each thing starts moving and stops, from the study's own animation classes
   (each element's --d and animation-duration). The glowing line, its light and its pools are marks
   with those timings; they are not drawn. The study's player also names nine steps on its scrubber
   ("the light sets off", "the largest falls short"); a deck has no scrubber, so those names are not
   here, and the warnings must flag the slide without them. Words: 134, the count the study renders. */
const at = (cls, start, dur) => `[data-slide="tonights-line"] .${cls}.enter { animation-delay: ${start}ms !important; animation-duration: ${dur}ms !important; }`;
const marks = [[1300, 760], [2840, 900], [200, 700], [640, 7420], [1720, 700], [1600, 700], [4520, 800], [5380, 560],
  [4420, 900], [4200, 1340], [5900, 760], [7000, 1000], [7650, 800], [5660, 500], [420, 420], [7980, 500], [480, 5340],
  [480, 7320], [7350, 900]];
const t = (cls, text, tag = 'text') => `<${tag} class="${cls}" data-in="fade">${text}</${tag}>`;
window.DECK = {
  title: 'Craft fixture: study 1v3',
  minutes: 1,
  notes: 'slide',
  slides: [{
    id: 'tonights-line',
    note: `Four decisions.`,
    html: `
      <p class="kicker">For decision</p>
      <h1 class="title">Four decisions, and what we propose</h1>
      ${marks.map((m, k) => `<i class="m mk${k}" data-in="fade"></i>`).join('')}
      <svg viewBox="0 0 1600 300" width="1600" height="300">
        ${t('d0', 'M')}${t('d1', 'T')}${t('d2', 'W')}${t('d3', 'T')}${t('d4', 'F')}${t('d5', 'S')}${t('d6', 'W')}${t('d7', 'S')}
        ${t('br', 'Central')}${t('br', 'Tannersby')}${t('br', 'Hollinsgate')}
        ${t('st', 'Stock')}${t('pr', 'Programmes')}${t('dl', 'Digital licences')}
        ${t('gp', '£287,080 gap')}${t('lg', 'largest £118,000')}${t('an', 'all nine £435,260')}
        ${t('to', 'Tonight')}${t('fb', 'February budget')}
      </svg>
      <div class="dec q1" data-in="fade"><b>1 Saturdays</b><p>Swap a quiet weekday afternoon for Saturday afternoon at each small branch. No extra cost.</p></div>
      <div class="dec q2" data-in="fade"><b>2 Late Lab</b><p>One focused version from our own budget: about 72 sessions a year, about £36,000.</p></div>
      <div class="dec q3" data-in="fade"><b>3 Growth money</b><p>Licences first: that is where waiting lists are longest.</p></div>
      <div class="dec q4" data-in="fade"><b>4 The 2027/28 gap</b><p>No single option closes it. We ask the board to choose a combination.</p></div>
      <div class="source s1" data-in="fade"><p>Illustrative. The nine costed options are drawn to the gap’s scale, each as long as its yearly saving.</p></div>
      <div class="source s2" data-in="fade"><p>Proposals from the Chief Executive’s paper to the board, 9 December 2026; costs from Finance’s budget summary draft 2.</p></div>
      <p class="num">9</p>`,
    css: [
      '[data-slide="tonights-line"] { font-size: 16px; } [data-slide="tonights-line"] .m { display: block; width: 8px; height: 8px; }',
      ...marks.map(([d, u], k) => at('mk' + k, d, u)),
      at('d0', 300, 850), at('d1', 340, 850), at('d2', 380, 850), at('d3', 420, 850), at('d4', 460, 850), at('d5', 500, 850),
      at('d6', 380, 850), at('d7', 1820, 600), at('br', 2446, 850), at('st', 3796, 700), at('pr', 3952, 700), at('dl', 4107, 700),
      at('gp', 5720, 850), at('lg', 6420, 850), at('an', 7850, 850), at('to', 420, 850), at('fb', 7900, 850),
      at('q1', 1940, 950), at('q2', 3480, 950), at('q3', 5100, 950), at('q4', 7880, 950),
      at('s1', 600, 850), at('s2', 660, 850),
    ].join('\n'),
  }],
};
