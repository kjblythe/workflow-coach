/* Panel A of the decisions slide from the 4 December 2026 re-run (run 20261204-133724), ported into the
   deck starter for its scale check: the same rows, labels, figures and sizes, and the slide's own CSS
   for them. In that run the "since Jan" label squeezed Tannersby's bars in their flex row, so its 21.9
   was drawn shorter than its 17.2 (T-432). Here each bar carries data-value inside a data-scale chart,
   as the README asks, and the starter's deck.css must keep every bar at the length its number gives. */
const HOURS = [
  { name: 'Tannersby',    before: 17.2, since: 21.9 },
  { name: 'Saltry',       before: 14.3, since: 18.6 },
  { name: 'Hobfell',      before: 16.3, since: 18.6 },
  { name: 'Oxlade Green', before: 12.2, since: 15.7 },
];
const PX = 5.6;
const rows = HOURS.map((b) => `
  <div class="hrow"><span class="bname">${b.name}</span><span class="pair">
    <span class="bar"><i class="before" data-value="${b.before}" style="width:${Math.round(b.before * PX)}px"></i><b class="v">${Math.round(b.before)}</b>${b.name === 'Tannersby' ? '<span class="when">Oct–Dec</span>' : ''}</span>
    <span class="bar"><i class="since" data-value="${b.since}" style="width:${Math.round(b.since * PX)}px"></i><b class="v">${Math.round(b.since)}</b>${b.name === 'Tannersby' ? '<span class="when">since Jan</span>' : ''}</span>
  </span></div>`).join('');
window.DECK = {
  title: 'Craft fixture: re-run panel A',
  minutes: 1,
  notes: 'slide',
  slides: [{
    id: 'decisions',
    note: `Saturday hours.`,
    html: `<div class="panels"><section class="panel">
      <div class="chart hours" data-scale="width" aria-label="Weekend visits per open hour">${rows}</div>
    </section></div>`,
    css: `
      [data-slide="decisions"] .panels { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); column-gap: 46px; }
      [data-slide="decisions"] .panel { min-width: 0; display: flex; flex-direction: column; gap: 16px; }
      [data-slide="decisions"] .hours { height: 250px; display: flex; flex-direction: column; justify-content: space-between; }
      [data-slide="decisions"] .hrow { display: grid; grid-template-columns: 112px minmax(0, 1fr); column-gap: 10px; align-items: center; }
      [data-slide="decisions"] .bname, [data-slide="decisions"] .v, [data-slide="decisions"] .when { font-size: 20px; }
      [data-slide="decisions"] .pair { display: flex; flex-direction: column; gap: 3px; }
      [data-slide="decisions"] .bar { display: flex; align-items: center; gap: 7px; }
      [data-slide="decisions"] .bar i { display: block; height: 13px; background: var(--quiet); }
      [data-slide="decisions"] .when { white-space: nowrap; margin-left: 2px; }`,
  }],
};
