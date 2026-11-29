/* slides.js: the Lamelle launch review. Each slide is one live piece: an approved slide study,
   drawn full bleed, played by the deck. The deck runs in two palettes, Brightfield (light) and
   Darkfield (wine); the switch at the top right remembers the choice. */
window.DECK_THEME = (function () {
  const key = 'lamelle-deck-palette';
  let theme = new URLSearchParams(location.search).get('theme');
  if (!theme) { try { theme = localStorage.getItem(key); } catch (e) { /* storage refused */ } }
  if (theme !== 'dark' && theme !== 'light') theme = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  document.documentElement.dataset.theme = theme;
  return { key, theme, src: (name, t) => `pieces/${name}.html?rest=1${t === 'dark' ? '&theme=dark' : ''}` };
})();
const SRC = (name) => DECK_THEME.src(name, DECK_THEME.theme);

window.DECK = {
  title: 'Synthesis launch review',
  minutes: 6,
  notes: 'beat',
  slides: [
    {
      id: 'cover',
      layout: 'full',
      html: `<div data-piece></div>`,
      piece: { name: 'cover', src: SRC('cover'), frame: 'full', steps: 1, title: 'Cover' },
      beats: [{ note: `The Synthesis launch review, for Helena. Five sources sit behind it: usage from 144 workspaces, 398 survey responses, eight interviews, 187 support tickets and a price test across 1,560 accounts. The question: what we launch in January, at what price, and what the first 90 days must show.` }],
    },
    {
      id: 'sources',
      layout: 'full',
      html: `<div data-piece></div>`,
      piece: { name: 'sources', src: SRC('sources'), frame: 'full', steps: 1, title: 'Sources' },
      beats: [{ note: `Too few people start: 19.8% of enabled seats were active in the best week, against a 30% target. Of those who do start, nearly three times as many keep going when two or more sources are connected: 543 of 886, against 54 of 243 with one or none.` }],
    },
    {
      id: 'accuracy',
      layout: 'full',
      html: `<div data-piece></div>`,
      piece: { name: 'accuracy', src: SRC('accuracy'), frame: 'full', steps: 1, title: 'Accuracy' },
      beats: [{ note: `This is the blocker. Users flagged a wrong citation on about one brief in every 26, 3.8%, against our limit of one in 50. We missed it in every week of the beta, and since unflagged briefs were never checked, 3.8% is a floor.` }],
    },
    {
      id: 'price',
      layout: 'full',
      html: `<div data-piece></div>`,
      piece: { name: 'price', src: SRC('price'), frame: 'full', steps: 1, title: 'Price' },
      beats: [{ note: `The price test cannot pick a price. Each price ran in a different region, and $20 also had a sales campaign behind it. Take out the campaign and CSM-owned accounts and $20 falls from 12.0% to 5.1%, but region is still tangled in.` }],
    },
    {
      id: 'cost',
      layout: 'full',
      html: `<div data-piece></div>`,
      piece: { name: 'cost', src: SRC('cost'), frame: 'full', steps: 1, title: 'Cost' },
      beats: [{ note: `Cost is fine on average: $1.86 a seat a month, under the $4 limit. The edges are the problem. Eight workspaces cost more than an $8 seat brings in, and the 14 most expensive carry 57.5% of all inference cost.` }],
    },
    {
      id: 'decision',
      layout: 'full',
      html: `<div data-piece></div>`,
      piece: { name: 'decision', src: SRC('decision'), frame: 'full', steps: 1, title: 'Decision' },
      beats: [{ note: `So, not January. Launch in Q2 once accuracy holds: fix exact-line citations first and tell Sales by December 23. Do not price per editor seat yet; test per-workspace pricing. The first 90 days must show flags under 2% every week, two or more sources at setup, and 30% of seats active.` }],
    },
  ],
};
