/* slides.js: the Halvercombe Libraries board pack, three slides. Each slide is one live piece:
   an approved slide study, drawn full bleed, played by the deck. */
const SRC = (name) => `pieces/${name}.html?rest=1`;

window.DECK = {
  title: 'Halvercombe board pack',
  minutes: 3,
  notes: 'beat',
  slides: [
    {
      id: 'cover',
      layout: 'full',
      html: `<div data-piece></div>`,
      piece: { name: 'cover', src: SRC('cover'), frame: 'full', steps: 1, title: 'Cover' },
      beats: [{ note: `The year in review, and four decisions. Each spine is one weekend of visits at our eight branches; the four in bold are the small branches, and each row is scaled to its own busiest weekend. The gaps are Christmas, and six weeks without Saltry’s returns.` }],
    },
    {
      id: 'saturdays',
      layout: 'full',
      html: `<div data-piece></div>`,
      piece: { name: 'saturdays', src: SRC('saturdays'), frame: 'full', steps: 1, title: 'Saturdays' },
      beats: [{ note: `From 10 January the four small branches closed at 1 pm on Saturdays. Saturday visits fell, from 122 to 77, but the hours still open went from 15 to 19 visitors an hour: about a quarter busier than a Saturday hour was, and busier than a weekday hour. Fewer hours, not less demand.` }],
    },
    {
      id: 'decisions',
      layout: 'full',
      html: `<div data-piece></div>`,
      piece: { name: 'decisions', src: SRC('decisions'), frame: 'full', steps: 1, title: 'Decisions' },
      beats: [{ note: `Four decisions. Three we recommend tonight, Saturdays after staff consultation. The fourth, the 2027/28 gap of £323,080, has no single option that closes it, so the board needs to choose a combination before the Council’s February budget.` }],
    },
  ],
};
