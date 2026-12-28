#!/usr/bin/env node
/* two-windows.mjs: the presenter view and the audience window, together, the way the talk runs.

     node checks/two-windows.mjs
     node checks/two-windows.mjs --only room    one part: talk, room, preview, hosted or linked (each starts
                                                a browser of its own, so parts can run side by side)

   Serves the deck over http on this machine only, opens both windows in a headless browser, drives
   the presenter with the keys' own functions and checks the audience follows:
     start      slide 1 waits for the first press in both windows
     forward    every press, every slide, both windows on the same beat
     end        on the last beat the presenter's Next press box shows the end card, never a slide
     finish     a press mid-beat finishes it in both windows; the next press moves on
     back       every beat back to the start, at rest, both windows in step
     join       an audience window opened mid-talk lands where the talk is, at rest, and moves no one,
                even one opened on slide 1 just after the first press
     quick      with motion turned off, every press moves on (none is spent finishing a still beat)
     reload     the presenter reloaded mid-talk comes back to the same beat
     drawing    an audience window that stops drawing shows as "not drawing" on the presenter
                (waiting for it up to 4.5 s)
     gone       a closed audience window shows as "gone"
     notes      on every move the current note's first line is in view, with notes longer than the panel
     full screen  F where the browser allows it starts full screen, with no notice
     key P      P in the audience window opens the presenter view in a second window, in step
   Then the deck from its folder inside another page, as an editor's or an app's preview pane shows it:
     preview    from this machine's server and from file:, it is not hosted: no hosted controls, no
                "click once" line, printing offered, E opens the print view, places written #2.2
   Then the same deck hosted, as a claude.ai Artifact shows it: inside another site's frame that is
   handed only the # part of the address, with pop-ups and full screen refused unless allowed:
     hosted     #presenter-1 opens the presenter view (opened first), #1 the audience; they stay in
                step; the addresses the deck writes keep to letters, digits and hyphens
     keys       a line says a click gives the keys focus; that click doesn't move the deck; then a
                real key press does
     refused    P with pop-ups refused, F with full screen refused or never answered, E or Ctrl-P (print): each
                shows a notice saying what to do instead, and opens nothing; the P notice closes once a
                presenter tab opens
     popup      P and the Presenter view button with pop-ups allowed still open no window (one opened
                from an Artifact comes up broken) and show the notice; when the host passes on its
                Artifact link, the notice shows it and one click copies it
   Then a copy of the deck with its own Artifact link written in, as /publish leaves it, on a host
   that stands in for claude.ai (the browser answers every https://claude.ai/ address itself, so
   nothing leaves this machine):
     linked     the Presenter view control is a real link to the deck's link with #presenter; P and a
                click on that control each open it in one new tab, which comes up as the presenter view,
                in step, and P again opens no second one; a presenter tab opened first opens the
                audience the same way with O; with pop-ups refused nothing opens and the notice keeps
                the link, until a presenter tab opens
   Then a copy of the deck with four slides planted after its own, for what goes wrong in the room:
     clock      a presenter view opened after a rehearsal starts at 0:00, whatever is left in the
                browser's storage or in a tab brought back later; one reloaded mid-talk keeps its time;
                P from a tab that was the presenter view before starts at 0:00 too; and with the room left
                on a late slide it waits there for the first beat played, and measures pace from that beat
     piece keys typing in a live piece's field, or Cmd-F and Ctrl-H there, leaves the deck alone; the
                arrows and a clicker's PageDown still drive it, also after a slider there was set with the
                mouse; a slider reached with Tab keeps its arrows
     sound      a slide's video stops when the slide is left, in both windows, and the presenter's copy
                of it is silent; in a window nobody has clicked it still plays, without its sound
     count      a number the count can't read one way arrives whole; one written 1,600 counts
     touch      on a touch screen a tap moves on and a swipe right goes back; a swipe down does
                nothing, nor does a drag across something that scrolls sideways
     spoken     a screen reader's tree names each slide, and the line it is told changes with the slide
     print      Ctrl-P (Cmd-P on a Mac) in the audience window, and in a live piece, opens the print view
                with every piece drawn and then its print dialog
   Last, cleanup: no temporary folder is left, which on Windows means no browser process outlived the stop.
   Each prints PASS or FAIL with the reason, after a line naming the browser. Needs Node 22 or later.
   The browser is CHROME=/path/to/browser when set, then Playwright's own Chromium (Chrome for Testing,
   which shows no Dock icon on a Mac: `npx playwright install chromium` puts it in), then an installed
   Chrome, Edge or Chromium (the installed Chrome shows in the Dock while it runs).
   When Playwright's Chromium is there but won't start (missing system libraries, a macOS too old for it),
   the check says why and tries the installed browser once instead.
     node checks/two-windows.mjs --which-browser   prints the browsers it would try, in order, one per line,
                                                   and starts nothing
   The server is this script's own. The browser runs with a fresh profile in a
   temporary folder and is stopped, with the processes it started, by the process id this script
   holds, never by name. Runs on a Mac, Linux and Windows. */
import { spawn, spawnSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { homedir, tmpdir } from 'node:os';
import { delimiter, dirname, join, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import http from 'node:http';

const DECK = join(dirname(fileURLToPath(import.meta.url)), '..');
const WINDOWS = process.platform === 'win32';
/* Where to look for a browser: CHROME first, then Playwright's own Chromium, then the usual places, then the
   PATH. Not Playwright's headless shell, which checks/run.py prefers: it is the old headless mode, which opens
   no pop-up and loads no deck framed by another site, so key P, preview, hosted and linked would fail in it */
const BROWSERS = [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
];
const isFile = (f) => { try { return statSync(f).isFile(); } catch (e) { return false; } };
/* Playwright's own Chromium, the newest whole build by its number (Playwright writes INSTALLATION_COMPLETE once
   a download finishes), from PLAYWRIGHT_BROWSERS_PATH when that is set and holds one (Playwright itself then
   uses only that folder), otherwise from across all of Playwright's usual folders: Chrome for Testing, made for
   tests, runs in the new headless mode with no Dock icon on a Mac (the installed Chrome shows one, even
   headless). On a Mac only Chrome for Testing: older Playwright builds were a plain Chromium.app, never seen to
   stay out of the Dock */
function playwrightChromium() {
  const usual = [join(homedir(), 'Library', 'Caches', 'ms-playwright'), join(homedir(), '.cache', 'ms-playwright'),
    process.env.LOCALAPPDATA && join(process.env.LOCALAPPDATA, 'ms-playwright')];
  const inside = [['Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing'], ['chrome'], ['chrome.exe']];
  const list = (d) => { try { return readdirSync(d); } catch (e) { return []; } };
  const newest = (roots) => {
    const builds = roots.filter(Boolean)
      .flatMap((root) => list(root).filter((d) => /^chromium-\d+$/.test(d)).map((d) => [Number(d.slice(9)), join(root, d)]))
      .filter(([, b]) => isFile(join(b, 'INSTALLATION_COMPLETE')))
      .sort((x, y) => y[0] - x[0]);   // chromium-1255 before chromium-999, whichever folder each is in
    for (const [, b] of builds) {
      for (const d of list(b).filter((d) => d.startsWith('chrome-'))) {
        for (const f of inside) if (isFile(join(b, d, ...f))) return join(b, d, ...f);
      }
    }
    return null;
  };
  const chosen = process.env.PLAYWRIGHT_BROWSERS_PATH;
  return (chosen && newest([chosen])) || newest(usual);
}
function onPath(name) {
  for (const dir of (process.env.PATH || '').split(delimiter).filter(Boolean)) {
    for (const ext of WINDOWS ? ['.exe', ''] : ['']) {
      const f = join(dir, name + ext);
      if (isFile(f)) return f;
    }
  }
  return null;
}
/* The browsers to try, in order, each with a line saying which it is and why: the CHROME setting alone, as
   it names the one to use; otherwise Playwright's Chromium, then an installed browser if that won't start */
function findBrowsers() {
  const env = process.env.CHROME;
  if (env && existsSync(env)) return [{ exe: env, why: 'the CHROME setting', playwright: false }];
  const missing = env ? `CHROME=${env} is not there, so ` : '';
  const test = playwrightChromium();
  const installed = BROWSERS.find((p) => existsSync(p)) || ['google-chrome', 'chromium', 'chrome', 'msedge'].map(onPath).find(Boolean);
  return [test && { exe: test, why: `${missing}Playwright's own Chromium, made for tests: no Dock icon on a Mac`, playwright: true },
    installed && { exe: installed, playwright: false, why: test ? 'an installed browser, as Playwright\'s Chromium did not start; on a Mac it shows in the Dock while this runs'
      : `${missing}an installed browser, as no Playwright Chromium was found; on a Mac it shows in the Dock while this runs (npx playwright install chromium adds one made for tests)` },
  ].filter(Boolean);
}
if (process.argv.includes('--which-browser')) {   // for tools/check.py and CI: the order alone, nothing started
  const order = findBrowsers();
  process.stdout.write(order.map((b) => b.exe).join('\n'));
  process.exit(order.length ? 0 : 1);
}
const PARTS = ['talk', 'room', 'preview', 'hosted', 'linked'];
const ONLY = process.argv.includes('--only') ? process.argv[process.argv.indexOf('--only') + 1] : '';
if (process.argv.includes('--only') && !PARTS.includes(ONLY)) { console.log(`FAIL run: --only takes one of ${PARTS.join(', ')}; nothing was checked`); process.exit(1); }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const lines = [];
const failed = new Set();
const pass = (c, m) => lines.push(`PASS ${c}: ${m}`);
const fail = (c, m) => { failed.add(c); lines.push(`FAIL ${c}: ${m}`); };

const children = [];
const temps = [];                       // every temporary folder this run makes, removed however it ends
const tempDir = (prefix) => { const d = mkdtempSync(join(tmpdir(), prefix)); temps.push(d); return d; };
/* Stops a process this script started and everything it started, and nothing else: on a Mac or Linux its
   own process group; Windows has none to signal, so taskkill stops the tree under that one process id */
function stop(p) {
  const running = p.exitCode === null && p.signalCode === null;
  if (!WINDOWS) try { process.kill(-p.pid, 'SIGKILL'); } catch (e) { /* the group is gone */ }   // its helpers too, even once it has exited
  else if (running) spawnSync('taskkill', ['/F', '/T', '/PID', String(p.pid)], { stdio: 'ignore', windowsHide: true, timeout: 30000 });
  if (running) try { p.kill('SIGKILL'); } catch (e) { /* gone */ }
}
function cleanup() {
  for (const p of children) stop(p);
  /* a browser just stopped on Windows can hold its profile's files for a moment */
  for (const d of temps) { try { rmSync(d, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }); } catch (e) { /* held open: the others still go */ } }
}
/* Ctrl-C, a stop, or the terminal closing leaves nothing running and no folder behind: the browser runs in a
   process group of its own, so it would outlive this script */
for (const [sig, n] of [['SIGINT', 2], ['SIGTERM', 15], ['SIGHUP', 1]]) process.on(sig, () => { cleanup(); process.exit(128 + n); });
const LIMIT_S = ONLY ? 240 : 480;      // the whole run takes about two and a half minutes on a quick machine
const limit = setTimeout(() => { fail('run', `did not finish within ${LIMIT_S} s`); report(); }, LIMIT_S * 1000);
function report() {
  clearTimeout(limit);
  cleanup();
  /* a folder still here means a process of the browser outlived the stop (Windows won't delete open files) */
  const left = temps.filter((d) => existsSync(d));
  if (left.length) fail('cleanup', `${left.length} temporary folder(s) still held after the browser was stopped: ${left.join(', ')}`);
  const result = failed.size ? `RESULT: FAIL (${[...failed].join(', ')})` : 'RESULT: PASS';
  console.log([...lines, result].join('\n'));
  process.exit(failed.size ? 1 : 0);
}


/* ---- a minimal DevTools protocol client over the browser's own WebSocket ---- */
let ws, seq = 0;
const pending = new Map();
const attached = [];                    // frames attached as their own targets: { parent, sessionId, url }
let onPaused = null;                    // answers a request the browser holds (Fetch), for the stand-in claude.ai
function cdp(method, params = {}, sessionId) {
  const id = ++seq;
  ws.send(JSON.stringify({ id, method, params, sessionId }));
  return new Promise((res, rej) => pending.set(id, { res, rej }));
}
async function openWindow(url, { focus = true } = {}) {
  const { targetId } = await cdp('Target.createTarget', { url, newWindow: true });
  const { sessionId } = await cdp('Target.attachToTarget', { targetId, flatten: true });
  if (focus) await cdp('Emulation.setFocusEmulationEnabled', { enabled: true }, sessionId);
  return { targetId, sessionId };
}
/* The deck inside a host page's frame: the frame is another site, so it is its own target */
async function frameOf(host) {
  await cdp('Target.setAutoAttach', { autoAttach: true, waitForDebuggerOnStart: false, flatten: true }, host.sessionId);
  for (let k = 0; k < 100; k++) {
    const f = attached.filter((a) => a.parent === host.sessionId).pop();
    if (f && (await ready(f))) return f;
    await sleep(100);
  }
  return null;
}
async function press(win, key) {
  const named = { ArrowRight: 39, ArrowLeft: 37 };
  const base = named[key] ? { key, code: key, windowsVirtualKeyCode: named[key] }
    : { key, code: 'Key' + key.toUpperCase(), text: key, windowsVirtualKeyCode: key.toUpperCase().charCodeAt(0) };
  await cdp('Input.dispatchKeyEvent', Object.assign({ type: named[key] ? 'rawKeyDown' : 'keyDown' }, base), win.sessionId);
  await cdp('Input.dispatchKeyEvent', Object.assign({ type: 'keyUp' }, base), win.sessionId);
}
async function click(win, x = 640, y = 400) {
  await cdp('Page.bringToFront', {}, win.sessionId);
  for (const type of ['mousePressed', 'mouseReleased']) await cdp('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 }, win.sessionId);
}
/* The browser answers https://deck.test/ itself, from a folder on this machine (nothing leaves it): a
   deck there is on a site of its own, as an Artifact's files are, never this machine's own server */
const TYPES = { html: 'text/html', htm: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json',
  svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', gif: 'image/gif', webp: 'image/webp', avif: 'image/avif', ico: 'image/x-icon',
  woff2: 'font/woff2', woff: 'font/woff', ttf: 'font/ttf', otf: 'font/otf', mp4: 'video/mp4', webm: 'video/webm', mp3: 'audio/mpeg', wav: 'audio/wav',
  txt: 'text/plain', csv: 'text/csv', md: 'text/markdown', xml: 'application/xml', pdf: 'application/pdf' };
function fromFolder(dir, url) {
  let file;
  try { file = join(dir, decodeURIComponent(new URL(url).pathname)); } catch (e) { return { code: 400, type: 'text/plain', body: Buffer.from('bad address') }; }
  if (file === dir || file === dir + sep || (existsSync(file) && statSync(file).isDirectory())) file = join(file, 'index.html');   // a folder: its index.html
  if (file.startsWith(dir + sep) && existsSync(file) && statSync(file).isFile()) return { code: 200, type: TYPES[file.split('.').pop()] || 'application/octet-stream', body: readFileSync(file) };
  return { code: 404, type: 'text/plain', body: Buffer.from('not found') };
}
const answer = (p, { code, type, body }) => cdp('Fetch.fulfillRequest', { requestId: p.requestId, responseCode: code,
  responseHeaders: [{ name: 'content-type', value: type }], body: body.toString('base64') }).catch(() => {});
const pages = () => cdp('Target.getTargets').then((r) => r.targetInfos.filter((t) => t.type === 'page'));
const toastText = (f) => ev(f, "(() => { const t = document.querySelector('.toast'); return t && t.classList.contains('open') ? t.textContent : ''; })()");
async function ev(win, expression) {
  const r = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }, win.sessionId);
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception ? r.exceptionDetails.exception.description : r.exceptionDetails.text);
  return r.result.value;
}
async function ready(win) {
  for (let k = 0; k < 100; k++) {
    try { if (await ev(win, 'window.__deckReady === true')) return true; } catch (e) { /* loading */ }
    await sleep(100);
  }
  return false;
}
const pos = (win) => ev(win, 'JSON.stringify(deck.state)').then(JSON.parse);
const chip = (win) => ev(win, "(document.querySelector('.pv .chip') || { textContent: '(no presenter view)' }).textContent");
const at = (s) => `${s.i + 1}.${s.b}`;
async function settle(ms = 250) { await sleep(ms); }

/* Starts the browser on a fresh profile and returns the address of its DevTools socket, or why it didn't
   start: every way a start fails (spawn throwing at once, as Windows does for a file that isn't a program,
   an 'error' event, an early exit, no answer) comes back the same way, so the caller can try the next one.
   A first start on a cold machine can take well over 10 s (seen on Windows runners), so each try waits up
   to 30 s, and a browser that exits or never answers is stopped and started once more; two misses are a
   real failure, with why. */
async function startBrowser(exe, extra = []) {
  const misses = [];
  for (let tryNo = 1; tryNo <= 2; tryNo++) {
    const profile = tempDir('deck-two-');
    /* --use-mock-keychain: no macOS Keychain prompt for a browser the user never opened, as Playwright starts it */
    let browser;
    try {
      browser = spawn(exe, ['--headless=new', '--no-first-run', '--no-default-browser-check', '--use-mock-keychain',
        '--user-data-dir=' + profile, '--remote-debugging-port=0', '--window-size=1280,800',
        '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding',
        '--disable-background-timer-throttling', '--block-new-web-contents=false', ...extra, 'about:blank'],
      { stdio: 'ignore', detached: !WINDOWS, windowsHide: true });   // its own process group, to stop it whole
    } catch (e) {   // thrown at once (EFTYPE on Windows): nothing started, so nothing to stop
      misses.push(`could not run it: ${e.message}`);
      continue;
    }
    children.push(browser);
    let spawnError = null;
    browser.once('error', (e) => { spawnError = e; });
    for (let k = 0; k < 300; k++) {
      let text = '';
      try { text = readFileSync(join(profile, 'DevToolsActivePort'), 'utf8'); } catch (e) { /* not there yet, or still being written (EBUSY on Windows) */ }
      const [p, path] = text.trim().split(/\r?\n/);
      if (/^\d+$/.test(p || '') && /^\/devtools\/browser\/[0-9a-f-]{36}$/.test(path || '')) return { wsUrl: `ws://127.0.0.1:${p}${path}` };   // whole, not half-written
      if (spawnError || browser.exitCode !== null || browser.signalCode !== null) break;
      await sleep(100);
    }
    misses.push(spawnError ? `could not run it: ${spawnError.message}`
      : browser.exitCode !== null || browser.signalCode !== null ? `it exited (${browser.exitCode ?? browser.signalCode})`
        : 'no answer within 30 s');
    stop(browser);
  }
  return { why: misses.map((m, i) => `try ${i + 1}: ${m}`).join('; ') };
}

async function main() {
  const order = findBrowsers();
  if (!order.length) { fail('run', 'no Chrome, Edge or Chromium found; set CHROME=/path/to/browser, or run npx playwright install chromium'); return report(); }
  /* the deck's folder over http on this machine only, served from this script (nothing else to install) */
  const server = http.createServer((req, res) => {
    const { code, type, body } = fromFolder(DECK, `http://127.0.0.1${req.url}`);
    res.writeHead(code, { 'content-type': type, 'cache-control': 'no-store' });
    res.end(req.method === 'HEAD' ? undefined : body);
  });
  await new Promise((r, j) => { server.once('error', j); server.listen(0, '127.0.0.1', r); });
  const port = server.address().port;
  /* Playwright's Chromium has no AppArmor profile on Ubuntu, so its sandbox can't start there; Playwright
     itself starts it with --no-sandbox, and so does this (it only ever opens this deck). One that won't start
     at all hands over to the installed browser, once */
  let wsUrl = null;
  const misses = [];
  for (const [k, b] of order.entries()) {
    const started = await startBrowser(b.exe, b.playwright && process.platform === 'linux' ? ['--no-sandbox'] : []);
    if (started.wsUrl) { wsUrl = started.wsUrl; lines.push(`Browser: ${b.exe} (${b.why})`); break; }
    misses.push(`${b.exe}: ${started.why}`);
    if (order[k + 1]) lines.push(`Browser: ${b.exe} did not start (${started.why}); trying ${order[k + 1].exe} instead`);
  }
  if (!wsUrl) { fail('run', `the browser did not start (${misses.join('. ')}). Set CHROME=/path/to/browser to name one that runs`); return report(); }
  ws = new WebSocket(wsUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.id && pending.has(d.id)) { const p = pending.get(d.id); pending.delete(d.id); d.error ? p.rej(new Error(d.error.message)) : p.res(d.result); }
    if (d.method === 'Target.attachedToTarget' && d.params.targetInfo.type === 'iframe') attached.push({ parent: d.sessionId, sessionId: d.params.sessionId, url: d.params.targetInfo.url });
    if (d.method === 'Target.attachedToTarget' && d.params.targetInfo.type === 'page' && d.params.waitingForDebugger) onPrintTab(d.params).catch(() => {});
    if (d.method === 'Fetch.requestPaused' && onPaused) onPaused(d.params);
  };
  for (let k = 0; k < 50; k++) { try { await fetch(`http://127.0.0.1:${port}/index.html`); break; } catch (e) { await sleep(100); } }

  const first = await openWindow(`http://127.0.0.1:${port}/index.html#1`);
  if (!(await ready(first))) { fail('run', 'a window did not load the deck'); return report(); }
  const beats = await ev(first, 'JSON.stringify(DECK.slides.map((s) => Math.max(1, (s.beats || []).length)))').then(JSON.parse);
  await cdp('Target.closeTarget', { targetId: first.targetId });
  const parts = { talk: () => talk(port, beats), room: () => room(beats), preview: () => preview(port), hosted: () => hosted(beats), linked };
  for (const part of ONLY ? [ONLY] : PARTS) {
    const before = lines.length;
    await parts[part]();
    if (lines.length === before) fail('run', `the ${part} part checked nothing`);
  }
  report();
}

/* ---- the talk: the presenter view and the audience window, from this machine's own server ---- */
async function talk(port, beats) {
  const url = `http://127.0.0.1:${port}/index.html`;
  const aud = await openWindow(url + '#1');
  const pres = await openWindow(url + '?view=presenter#1');
  if (!(await ready(aud)) || !(await ready(pres))) { fail('run', 'a window did not load the deck'); return; }
  await settle(1200);

  const total = beats.reduce((a, n) => a + n, 0);

  /* start */
  const a0 = await pos(aud), p0 = await pos(pres);
  if (a0.mode === 'start' && p0.mode === 'start' && a0.i === 0 && p0.i === 0) pass('start', 'slide 1 waits in both windows');
  else fail('start', `expected both waiting on slide 1; audience ${at(a0)} ${a0.mode}, presenter ${at(p0)} ${p0.mode}`);
  const c0 = await chip(pres);
  if (c0 === 'Audience in step') pass('start', 'the presenter says "Audience in step"');
  else fail('start', `the presenter's chip says "${c0}" with the audience window open`);

  /* join, early: the first press made, then a window opened on slide 1 must not play it again */
  await ev(pres, 'deck.next()');
  await settle(300);
  const early = await openWindow(url + '#1');
  await ready(early);
  await settle(1500);
  const e1 = await pos(early);
  const eMoving = await ev(early, "document.querySelectorAll('.enter').length");
  if (e1.i === 0 && e1.b === 1 && e1.mode === 'rest' && !eMoving) pass('join', 'a window opened on slide 1 after the first press arrived at rest, with no replay');
  else fail('join', `a window opened after the first press is on ${at(e1)} in mode ${e1.mode}, ${eMoving} element(s) replaying`);
  await cdp('Target.closeTarget', { targetId: early.targetId });

  /* forward: press until the end, each press waiting for the beat to settle (up to 5 s) */
  let bad = 0, presses = 0;
  for (let k = 0; k < total + 5; k++) {
    const before = await pos(pres);
    if (before.i === beats.length - 1 && before.b === beats[before.i] && before.mode !== 'start') break;
    await ev(pres, 'deck.next()');
    presses++;
    for (let w = 0; w < 50 && await ev(pres, 'deck.pressWill()') === 'finish'; w++) await sleep(100);
    await settle(200);
    const p = await pos(pres), a = await pos(aud);
    if (p.i !== a.i || p.b !== a.b) { bad++; if (bad < 4) fail('forward', `after press ${presses} the presenter is on ${at(p)}, the audience on ${at(a)}`); }
    if (await ev(pres, 'deck.pressWill()') === 'finish') {
      bad++;
      const what = await ev(aud, `deck.stage.running().map((x) => (x.animationName || x.transitionProperty || 'animation') + ' on ' + (x.effect.target ? x.effect.target.tagName.toLowerCase() + '.' + [...x.effect.target.classList].join('.') : '?') + ' (' + Math.round(x.effect.getComputedTiming().endTime) + ' ms)').join('; ') || 'nothing in the audience window'`);
      fail('forward', `after press ${presses} the beat on ${at(p)} still counts as playing after 5 s: ${what}`);
    }
  }
  const pe = await pos(pres);
  if (!bad && pe.i === beats.length - 1 && pe.b === beats[pe.i]) pass('forward', `${presses} presses to the last beat, the audience on the same beat after each`);
  else if (!bad) fail('forward', `stopped on ${at(pe)}, not the last beat`);

  /* end: on the last beat the presenter's Next press box shows the end card and no slide, whether the
     talk got there press by press or by a jump from slide 1 (End); a beat back, the preview returns */
  const nextBox = `(() => {
      const box = document.querySelector('.pv-next');
      const seen = (el) => el.checkVisibility({ visibilityProperty: true, opacityProperty: true });
      const slide = [...box.querySelectorAll('.slide')].find(seen);
      return { card: seen(box.querySelector('.pv-end')), slide: slide ? +slide.dataset.index + 1 : 0,
        up: document.querySelector('.pv-upnext').textContent };
    })()`;
  const endMisses = [];
  const atEnd = async (how) => {
    const n = await ev(pres, nextBox);
    if (!n.card || n.slide || n.up !== 'Up next: the end') endMisses.push(`${how}: the box shows ${n.slide ? 'slide ' + n.slide : n.card ? 'the end card' : 'nothing'} under "${n.up}"`);
  };
  await atEnd('press by press');
  await ev(pres, 'deck.prev()');
  await settle(300);
  const back1 = await ev(pres, nextBox);
  if (back1.card || back1.slide !== beats.length) endMisses.push(`a beat back from the end: the box shows ${back1.card ? 'the end card' : back1.slide ? 'slide ' + back1.slide : 'nothing'}, not slide ${beats.length}`);
  await ev(pres, "deck.go(1, 1, 'rest')");
  await settle(300);
  await ev(pres, `deck.go(${beats.length}, ${beats[beats.length - 1]}, 'rest')`);
  await settle(300);
  await atEnd('jumped from slide 1');
  if (!endMisses.length) pass('end', 'on the last beat the Next press box shows the end card and no slide, press by press or by a jump; a beat back it shows the last slide again');
  else fail('end', endMisses.join('; '));
  await settle(500);

  /* back: every beat back to the start, at rest */
  bad = 0;
  for (let k = 0; k < total + 2; k++) {
    const before = await pos(pres);
    if (before.i === 0 && before.b === 1) break;
    await ev(pres, 'deck.prev()');
    await settle(200);
    const p = await pos(pres), a = await pos(aud);
    if (p.i !== a.i || p.b !== a.b || a.mode !== 'rest') { bad++; if (bad < 4) fail('back', `the presenter on ${at(p)}, the audience on ${at(a)} (${a.mode})`); }
  }
  if (!bad) pass('back', 'every beat back to slide 1, both windows at rest and in step');

  /* finish: find a beat that moves, press into it, press again at once */
  let found = false;
  for (let i = 0; i < beats.length && !found; i++) {
    for (let b = 1; b < beats[i] && !found; b++) {
      await ev(pres, `deck.go(${i + 1}, ${b}, 'rest')`);
      await settle(300);
      await ev(pres, 'deck.next()');
      await settle(60);
      if (!(await ev(aud, 'deck.stage.playing()'))) continue;
      found = true;
      const will = await ev(pres, 'deck.pressWill()');
      await ev(pres, 'deck.next()');
      await settle(500);
      const a = await pos(aud), p = await pos(pres);
      const still = await ev(aud, 'deck.stage.playing()');
      if (will === 'finish' && a.fin === a.play && p.fin === p.play && !still && a.b === b + 1) pass('finish', `a second press finished slide ${i + 1}'s beat ${b + 1} in both windows without moving on`);
      else fail('finish', `press during the beat: label "${will}", audience fin ${a.fin === a.play}, presenter fin ${p.fin === p.play}, audience still moving ${still}, audience on ${at(a)}`);
      await ev(pres, 'deck.next()');
      await settle(200);
      const p2 = await pos(pres);
      if (p2.b === b + 2 || (b + 1 === beats[i] && p2.i === i + 1)) pass('finish', 'the next press moved on');
      else fail('finish', `after the finish, the next press left the presenter on ${at(p2)}`);
    }
  }
  if (!found) pass('finish', 'no beat in this deck moves past its first frame; nothing to finish');

  /* join: the talk mid-way, a second audience window opened at slide 1 */
  const mid = Math.min(1, beats.length - 1);
  await ev(pres, `deck.go(${mid + 1}, ${beats[mid]}, 'rest')`);
  await settle(1200);
  const late = await openWindow(url + '#1');
  await ready(late);
  await settle(1800);
  const l = await pos(late), pj = await pos(pres), aj = await pos(aud);
  if (l.i === mid && l.b === beats[mid] && l.mode === 'rest' && pj.i === mid && aj.i === mid) pass('join', `a window opened mid-talk landed on ${at(l)} at rest and moved no one`);
  else fail('join', `late window on ${at(l)} (${l.mode}); presenter ${at(pj)}, audience ${at(aj)}`);
  await cdp('Target.closeTarget', { targetId: late.targetId });

  /* reload: the presenter reloaded mid-talk */
  await cdp('Page.reload', {}, pres.sessionId);
  await settle(300);
  await ready(pres);
  await settle(1800);
  const pr = await pos(pres), ar = await pos(aud);
  if (pr.i === mid && pr.b === beats[mid] && ar.i === mid && ar.b === beats[mid]) pass('reload', `the presenter came back on ${at(pr)}; the audience stayed`);
  else fail('reload', `after a reload the presenter is on ${at(pr)}, the audience on ${at(ar)}`);

  /* quick: motion off, presses 400 ms apart; each one moves on */
  const reduce = { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] };
  await cdp('Emulation.setEmulatedMedia', reduce, aud.sessionId);
  await cdp('Emulation.setEmulatedMedia', reduce, pres.sessionId);
  await ev(pres, "deck.go(1, 1, 'rest')");
  await settle(1200);
  const flat = (s) => beats.slice(0, s.i).reduce((a, n) => a + n, 0) + s.b;
  const q0 = flat(await pos(pres));
  const want = Math.min(3, total - q0);
  for (let k = 0; k < want; k++) { await ev(pres, 'deck.next()'); await settle(400); }
  const q1 = await pos(pres), qa = await pos(aud);
  if (flat(q1) - q0 === want && qa.i === q1.i && qa.b === q1.b) pass('quick', `${want} presses 400 ms apart moved ${want} beats in both windows`);
  else fail('quick', `${want} presses moved the presenter ${flat(q1) - q0} beat(s) to ${at(q1)}; the audience is on ${at(qa)}`);
  await cdp('Emulation.setEmulatedMedia', { features: [] }, aud.sessionId);
  await cdp('Emulation.setEmulatedMedia', { features: [] }, pres.sessionId);
  await ev(pres, `deck.go(${mid + 1}, ${beats[mid]}, 'rest')`);
  await settle(1200);

  /* notes: notes longer than the panel, the panel scrolled to its foot before each move (as a
     presenter reading ahead leaves it); after the move the current note's first line is in view */
  if (beats.length > 1) {
    const k = Math.min(mid, beats.length - 2);
    await ev(pres, `window.__notes = DECK.slides.map((s) => (s.beats || []).map((b) => b.note));
      [${k}, ${k + 1}].forEach((i) => DECK.slides[i].beats.forEach((b, j) => { b.note = 'Beat ' + (j + 1) + ' starts here. ' + 'A long note that runs past the foot of the panel. '.repeat(40); }));
      true`);
    await ev(pres, `deck.go(${k + 1}, 1, 'rest')`);
    await settle(400);
    const firstLine = `(() => {
      const box = document.querySelector('.pv-notes'), cur = box.querySelector('li.now, li.waiting');
      if (!cur) return 'no current note';
      const b = box.getBoundingClientRect(), top = cur.getBoundingClientRect().top - b.top - box.clientTop;
      const line = parseFloat(getComputedStyle(cur).lineHeight) || 30;
      if (box.scrollHeight <= box.clientHeight) return 'the notes fit the panel, so nothing was tested';
      return top >= -1 && top + line <= box.clientHeight ? '' :
        'beat ' + cur.dataset.beat + "'s note starts " + Math.round(top) + ' px from the top of a ' + box.clientHeight + ' px panel (scrolled ' + Math.round(box.scrollTop) + ' px)';
    })()`;
    const misses = [];
    for (let n = 0; n < beats[k] + 1; n++) {
      await ev(pres, "(() => { const box = document.querySelector('.pv-notes'); box.scrollTop = box.scrollHeight; return true; })()");
      if (n < beats[k]) {
        await ev(pres, 'deck.next()');
        for (let w = 0; w < 50 && await ev(pres, 'deck.pressWill()') === 'finish'; w++) await sleep(100);
      } else await ev(pres, 'deck.prev()');
      await settle(200);
      const where = at(await pos(pres));
      const miss = await ev(pres, firstLine);
      if (miss) misses.push(`on ${where}, ${miss}`);
    }
    if (!misses.length) pass('notes', `with notes longer than the panel, every move from ${k + 1}.1 to ${k + 2}.1 and back showed the current note's first line`);
    else fail('notes', `the current note's first line was out of view after a move: ${misses.slice(0, 3).join('; ')}`);
    await ev(pres, `DECK.slides.forEach((s, i) => (s.beats || []).forEach((b, j) => { b.note = window.__notes[i][j]; })); true`);
    await ev(pres, `deck.go(${mid + 1}, ${beats[mid]}, 'rest')`);
    await settle(1200);
  }

  /* drawing: the audience window stops drawing (as macOS does to a hidden window); timers keep running */
  /* the deck needs 2 s with no frame, then its next once-a-second report, then the presenter's
     quarter-second refresh: about 3.25 s at worst, so this waits for the chip up to 4.5 s */
  await ev(aud, 'window.requestAnimationFrame = () => 0; true');
  const quietFrom = Date.now();
  let cq = await chip(pres);
  while (cq !== 'Audience not drawing' && Date.now() - quietFrom < 4500) { await sleep(100); cq = await chip(pres); }
  const quietAfter = ((Date.now() - quietFrom) / 1000).toFixed(1);
  if (cq === 'Audience not drawing') pass('drawing', `an audience window that stopped drawing shows as "Audience not drawing" (after ${quietAfter} s)`);
  else fail('drawing', `the chip still says "${cq}" ${quietAfter} s after the audience window stopped drawing`);

  /* gone: the audience window closed */
  await cdp('Target.closeTarget', { targetId: aud.targetId });
  await settle(800);
  const cg = await chip(pres);
  if (cg === 'Audience window gone') pass('gone', 'a closed audience window shows as "Audience window gone"');
  else fail('gone', `the chip says "${cg}" after the audience window closed`);

  /* key P: the presenter view opened from the audience window, as a presenter does */
  const solo = await openWindow(url + '#1');
  await ready(solo);
  await settle(800);

  /* full screen: F where the browser allows it starts full screen, and no notice ever shows (headless
     Chrome refuses full screen until it is granted) */
  await cdp('Browser.setPermission', { permission: { name: 'fullscreen', allowWithoutGesture: true }, setting: 'granted', origin: `http://127.0.0.1:${port}` });
  await click(solo);
  await ev(solo, `window.__fsNotice = false; new MutationObserver(() => {
      if (/full screen/i.test(document.querySelector('.toast').textContent) && document.querySelector('.toast').classList.contains('open')) window.__fsNotice = true;
    }).observe(document.querySelector('.toast'), { attributes: true, childList: true, subtree: true }); true`);
  await press(solo, 'f');
  await settle(3000);
  const fsOn = await ev(solo, '!!document.fullscreenElement'), fsNotice = await ev(solo, 'window.__fsNotice');
  if (fsOn && !fsNotice) pass('full screen', 'F started full screen, and no notice showed');
  else fail('full screen', `after F, full screen ${fsOn ? 'started' : 'did not start'} and ${fsNotice ? 'a notice showed' : 'no notice showed'}`);
  if (fsOn) { await press(solo, 'f'); await settle(400); }
  await ev(solo, "deck.go(1, 1, 'rest'); true");
  await settle(400);

  const seen = new Set((await pages()).map((t) => t.targetId));
  await click(solo);
  await press(solo, 'p');
  let popup = null;
  for (let k = 0; k < 30 && !popup; k++) { await sleep(100); popup = (await pages()).find((t) => !seen.has(t.targetId)); }
  if (!popup) fail('key P', 'P in the audience window opened no window');
  else {
    const { sessionId } = await cdp('Target.attachToTarget', { targetId: popup.targetId, flatten: true });
    const pw = { targetId: popup.targetId, sessionId };
    await ready(pw);
    await settle(1200);
    await ev(pw, 'deck.next()');
    await settle(700);
    const role = await ev(pw, "document.body.classList.contains('presenter')");
    const sp = await pos(pw), sa = await pos(solo), sc = await chip(pw);
    if (role && sp.i === sa.i && sp.b === sa.b && sc === 'Audience in step') pass('key P', 'P opened the presenter view in a second window, in step with the audience');
    else fail('key P', `P opened the ${role ? 'presenter' : 'audience'} view; presenter on ${at(sp)}, audience on ${at(sa)}, chip "${sc}"`);
    await cdp('Target.closeTarget', { targetId: popup.targetId });
  }
  await cdp('Target.closeTarget', { targetId: solo.targetId });
  await cdp('Target.closeTarget', { targetId: pres.targetId });
}

/* ---- in the room: a copy of the deck with four slides of its own at the end ----
   One holds a live piece with a text field, one a video with sound (a WAV written here: nothing to ship),
   one the counts, and one has no heading. Every window is on the copy, served from this machine. */
const PLANTED = `
;(() => {
  const n = [{ note: 'x' }];
  DECK.title = 'room check';
  DECK.minutes = 3;
  DECK.slides.push(
    { id: 'room-piece', html: '<h1>A piece with a field</h1><div data-piece></div>', piece: { src: 'pieces/room-check.html', steps: 1 }, beats: [{ note: 'x' }, { note: 'x' }] },
    { id: 'room-sound', html: '<h1>A clip<br>with <b>s</b>ound</h1><video src="media/room-check.wav" data-play-at="1"></video><audio src="media/room-check.wav" autoplay loop></audio>', beats: n },
    { id: 'room-count', html: '<h1>Counts</h1><b data-count>2,5%</b><b data-count>1 600</b><b data-count>Q3 2026: 40%</b><b data-count>1.600</b><b data-count>.25</b><b data-count>2½</b><b data-count>1,600</b><b data-count>1,200 m²</b>', beats: n },
    { id: 7, html: '<p>No heading, and a number for an id</p><div id="wide" style="width:600px;overflow-x:auto"><div style="width:3000px;height:200px">A wide table</div></div>', beats: n });
})();
`;
/* the live piece: the deck's own pieces/placeholder.html, so its protocol block is what gets checked, with a
   field and a button added. A deck that has replaced it gets a bare stand-in, and its pieces' keys aren't checked */
function fieldPiece() {
  const file = join(DECK, 'pieces', 'placeholder.html');
  const from = existsSync(file) ? readFileSync(file, 'utf8') : '';
  const own = /<body[^>]*>/i.test(from) && from.includes('piece:key');
  return { own, html: own ? from.replace(/<body[^>]*>/i, '$&<div style="position:relative;z-index:9"><input id="field"><button id="button">Go</button><input id="slider" type="range" min="0" max="10" value="7"></div>')
    : "<!doctype html><title>Stand-in</title><body><p>Stand-in piece</p><script>parent.postMessage({ type: 'piece:ready', steps: 1 }, '*')</script>" };
}
function tone(seconds) {                 // a quiet mono WAV, 8-bit, 8000 samples a second
  const n = 8000 * seconds, b = Buffer.alloc(44 + n);
  b.write('RIFF', 0); b.writeUInt32LE(36 + n, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22);
  b.writeUInt32LE(8000, 24); b.writeUInt32LE(8000, 28); b.writeUInt16LE(1, 32); b.writeUInt16LE(8, 34); b.write('data', 36); b.writeUInt32LE(n, 40);
  for (let k = 0; k < n; k++) b[44 + k] = 128 + Math.round(4 * Math.sin(k / 6));
  return b;
}
async function room(beats) {
  const piece = fieldPiece();
  const copy = tempDir('deck-room-');
  cpSync(DECK, copy, { recursive: true });
  writeFileSync(join(copy, 'slides.js'), readFileSync(join(copy, 'slides.js'), 'utf8') + PLANTED);
  mkdirSync(join(copy, 'media'), { recursive: true });
  writeFileSync(join(copy, 'media', 'room-check.wav'), tone(20));
  mkdirSync(join(copy, 'pieces'), { recursive: true });
  writeFileSync(join(copy, 'pieces', 'room-check.html'), piece.html);
  const server = http.createServer(async (req, res) => {
    if (req.url.includes('room-check.html')) await sleep(900);               // a piece slow to load, so a print that doesn't wait for it shows
    const { code, type, body } = fromFolder(copy, `http://127.0.0.1${req.url}`);
    res.writeHead(code, { 'content-type': type, 'cache-control': 'no-store' });
    res.end(body);
  });
  await new Promise((r, j) => { server.once('error', j); server.listen(0, '127.0.0.1', r); });
  const url = `http://127.0.0.1:${server.address().port}/index.html`;
  const PIECE = beats.length + 1, SOUND = PIECE + 1, COUNT = PIECE + 2;     // the planted slides, by number
  const tabs = [];
  /* motion on, whatever this machine is set to: with it off (as on GitHub's Windows machines) the deck rightly
     shows every video and count at rest, and there would be nothing here to watch */
  const moving = (w) => cdp('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] }, w.sessionId);
  const open = async (u, before) => {
    if (!before) { const w = await openWindow(u); tabs.push(w); await moving(w); await ready(w); return w; }
    const w = await openWindow('about:blank');                              // before: a script run ahead of the page's own
    tabs.push(w);
    await cdp('Page.enable', {}, w.sessionId);
    const { identifier } = await cdp('Page.addScriptToEvaluateOnNewDocument', { source: before }, w.sessionId);
    await cdp('Page.navigate', { url: u }, w.sessionId);
    await settle(300);
    await ready(w);
    await cdp('Page.removeScriptToEvaluateOnNewDocument', { identifier }, w.sessionId);
    return w;
  };
  const close = async (w) => { try { await cdp('Target.closeTarget', { targetId: w.targetId }); } catch (e) { /* gone */ } };
  const until = async (test, ms = 3000) => { for (let t = 0; t < ms; t += 100) { if (await test()) return true; await sleep(100); } return false; };
  const newPage = async (seen) => {
    let t = null;
    await until(async () => { t = (await pages()).find((x) => !seen.has(x.targetId)); return t; });
    if (!t) return null;
    const { sessionId } = await cdp('Target.attachToTarget', { targetId: t.targetId, flatten: true });
    const w = { targetId: t.targetId, sessionId };
    tabs.push(w);
    await ready(w);
    return w;
  };
  const ids = async () => new Set((await pages()).map((t) => t.targetId));
  const keyIn = async (win, key, extra = {}) => {
    for (const type of ['rawKeyDown', 'keyUp']) await cdp('Input.dispatchKeyEvent', Object.assign({ type, key }, extra), win.sessionId);
  };
  const clock = async (w) => { const m = (await ev(w, "document.querySelector('.clock').textContent")).match(/^(\d+):(\d+)/); return m ? m[1] * 60 + +m[2] : -1; };
  try {
    /* clock: a rehearsal an hour old, left where an earlier deck.js kept it and in this tab's own storage */
    const hour = 'const t = Date.now() - 3600000; const c = JSON.stringify({ start: t, paused: 0, held: 0, seen: t }); ' +
      "for (const s of [localStorage, sessionStorage]) for (const k of ['deck-clock:room check', 'deck-clock:' + location.pathname + ':room check']) if (location.protocol !== 'about:') s.setItem(k, c);";
    const pres = await open(url + '#presenter-1', `try { ${hour} } catch (e) { /* about:blank */ }`);
    await settle(400);
    const c0 = await clock(pres);
    await ev(pres, 'deck.go(1, 1, "play")');
    await settle(2300);
    const c1 = await clock(pres);
    await cdp('Page.reload', {}, pres.sessionId);
    await settle(300);
    await ready(pres);
    await settle(400);
    const c2 = await clock(pres);
    if (c0 === 0 && c1 >= 2 && c1 < 10) pass('clock', 'a presenter view opened with an hour-old rehearsal left behind started at 0:00');
    else fail('clock', `with an hour-old rehearsal left behind, the presenter view opened at ${c0} s and read ${c1} s two seconds into the talk`);
    if (c2 >= c1 && c2 < c1 + 10) pass('clock', `reloaded mid-talk, it kept its time (${c1} s, then ${c2} s)`);
    else fail('clock', `reloaded mid-talk, the clock went from ${c1} s to ${c2} s`);
    /* the same tab goes back to the audience view, then P: the new window starts with a copy of its storage */
    await ev(pres, "document.querySelector('[data-do=\"exit\"]').click(); true").catch(() => {});
    await until(() => ev(pres, "window.__deckReady === true && !document.body.classList.contains('presenter')").catch(() => false));
    let seen = await ids();
    await click(pres);
    await press(pres, 'p');
    const again = await newPage(seen);
    if (!again) fail('clock', 'P from a tab that had been the presenter view opened no window');
    else {
      await settle(600);
      const c3 = await clock(again);
      if (c3 >= 0 && c3 < 2) pass('clock', 'P from a tab that had been the presenter view opened a new one at 0:00');
      else fail('clock', `P from a tab that had been the presenter view opened a new one at ${c3} s`);
      await close(again);
    }
    /* the room still on a late slide, as a rehearsal leaves it: the clock waits for the talk's first beat */
    await ev(pres, `deck.go(${COUNT}, 1, 'rest'); true`);
    seen = await ids();
    await click(pres, 640, 8);
    await ev(pres, `deck.go(${COUNT}, 1, 'rest'); true`);
    await press(pres, 'p');
    const after = await newPage(seen);
    if (!after) fail('clock', 'P with the room on a late slide opened no window');
    else {
      await settle(2200);
      const there = (await pos(after)).i + 1, w1 = await clock(after);
      await ev(after, "deck.go(1, 1, 'rest'); true");
      await settle(400);
      const w2 = await clock(after);
      await ev(after, 'deck.next(); true');
      await settle(1500);
      const w3 = await clock(after);
      if (there === COUNT && w1 === 0 && w2 === 0 && w3 >= 1 && w3 < 5) pass('clock', 'opened with the room still on a late slide, it waited at 0:00 through the way back to slide 1, and the first beat played started it');
      /* pace, as a presenter view opened again mid-talk has it: the clock starts at zero on a late slide */
      await ev(after, `(() => { const b = document.querySelector('[data-do="reset"]'); b.click(); b.click(); deck.go(${PIECE}, 1, 'rest'); return true; })()`);
      await settle(300);
      await ev(after, 'deck.next(); true');
      await settle(900);
      const pace = await ev(after, "document.querySelector('.drift').textContent"), w4 = await clock(after);
      if (pace === 'On pace' && w4 < 4) pass('clock', 'started from zero on a late slide, it measures pace from there: "On pace"');
      else fail('clock', `started from zero on a late slide, at ${w4} s it says "${pace}"`);
      if (!(there === COUNT && w1 === 0 && w2 === 0 && w3 >= 1 && w3 < 5)) fail('clock', `opened with the room on slide ${COUNT}, the presenter (on ${there}) read ${w1} s, ${w2} s back on slide 1, and ${w3} s after the first beat`);
      await close(after);
    }
    await close(pres);

    if (piece.own) await pieceKeys();
    else lines.push('NOTE piece keys: not checked: this deck no longer has pieces/placeholder.html with its protocol block. Type in each live piece\'s own fields and see that the deck stays put');

    /* piece keys: real key presses, with the focus in a live piece's field, then on its button */
    async function pieceKeys() {
    const aud = await open(url + '#' + PIECE);
    const inPiece = (code) => ev(aud, `(() => { const d = document.querySelector('.slide.current iframe').contentDocument; return ${code}; })()`);
    await until(() => inPiece("!!d.getElementById('field')").catch(() => false));
    await settle(500);
    await ev(aud, 'window.__asked = []; window.open = (u) => { __asked.push(u); return null; }; Element.prototype.requestFullscreen = () => { __asked.push("full screen"); return Promise.resolve(); }; true');
    const calm = async (what) => {
      await settle(250);
      const s = await pos(aud), asked = await ev(aud, '__asked.splice(0).join(", ")');
      const off = [s.i + 1 !== PIECE || s.b !== 1 ? `moved the deck to ${at(s)}` : '', s.c !== 'regular' ? 'switched high contrast' : '', asked ? `asked for ${asked}` : ''].filter(Boolean).join(' and ');
      if (off) { keysOff.push(`${what} ${off}`); await ev(aud, `deck.go(${PIECE}, 1, 'rest'); if (deck.state.c !== 'regular') dispatchEvent(new KeyboardEvent('keydown', { key: 'h' })); true`); }
    };
    const keysOff = [];
    await inPiece("(d.getElementById('field').focus(), true)");
    for (const k of ['f', 'h', 'p', 'e']) await press(aud, k);
    await press(aud, 'ArrowRight');
    await keyIn(aud, ' ', { code: 'Space', windowsVirtualKeyCode: 32 });
    await keyIn(aud, 'End', { code: 'End', windowsVirtualKeyCode: 35 });
    const typed = await inPiece("d.getElementById('field').value");
    await calm(`typing in the piece's field`);
    if (!/^fhpe/.test(typed)) keysOff.push(`the field holds "${typed}", not what was typed`);
    await inPiece("(d.getElementById('field').blur(), d.body.tabIndex = -1, d.body.focus(), true)");
    await keyIn(aud, 'f', { code: 'KeyF', windowsVirtualKeyCode: 70, modifiers: 4 });
    await keyIn(aud, 'h', { code: 'KeyH', windowsVirtualKeyCode: 72, modifiers: 2 });
    await calm('Cmd-F or Ctrl-H in the piece');
    await inPiece("(d.getElementById('button').focus(), true)");
    await keyIn(aud, ' ', { code: 'Space', windowsVirtualKeyCode: 32 });
    await calm("Space on the piece's button");
    if (!keysOff.length) pass('piece keys', 'typing in a live piece\'s field, Cmd-F, Ctrl-H and Space on its button all left the deck alone');
    else fail('piece keys', keysOff.join('; '));
    await inPiece("(d.getElementById('field').focus(), true)");
    await keyIn(aud, 'PageDown', { code: 'PageDown', windowsVirtualKeyCode: 34 });
    const byClicker = await until(async () => (await pos(aud)).b === 2);
    await inPiece("(d.getElementById('field').blur(), d.body.focus(), true)");
    await press(aud, 'ArrowLeft');
    const byArrow = await until(async () => (await pos(aud)).b === 1);
    if (byClicker && byArrow) pass('piece keys', 'a clicker\'s PageDown and the arrows, pressed inside the piece, still drove the deck');
    else fail('piece keys', `inside the piece, a clicker's PageDown ${byClicker ? 'worked' : 'did nothing'} and the left arrow ${byArrow ? 'worked' : 'did nothing'}`);
    /* a slider set with the mouse, then the arrows: the talk goes on, and the slider stays where it was put */
    await inPiece("(d.getElementById('slider').value = 7, true)");
    const knob = await ev(aud, `(() => { const f = document.querySelector('.slide.current iframe'), F = f.getBoundingClientRect(), z = F.width / f.clientWidth, r = f.contentDocument.getElementById('slider').getBoundingClientRect(); return { x: F.left + (r.left + r.width * .7) * z, y: F.top + (r.top + r.height / 2) * z }; })()`);
    await click(aud, knob.x, knob.y);
    const put = await inPiece("d.activeElement.id + ' ' + d.getElementById('slider').value");
    await press(aud, 'ArrowRight');
    const on = await until(async () => (await pos(aud)).b === 2);
    await press(aud, 'ArrowLeft');
    const back = await until(async () => (await pos(aud)).b === 1);
    const kept = await inPiece("d.activeElement.id + ' ' + d.getElementById('slider').value");
    if (/^slider/.test(put) && on && back && kept === put) pass('piece keys', 'after a slider in the piece was set with the mouse, the arrows drove the deck and left the slider where it was put');
    else fail('piece keys', `after a click on a slider (${put}), the right arrow ${on ? 'moved the deck on' : 'did nothing'} and the left ${back ? 'moved it back' : 'did not move it back'}; then ${kept}`);
    /* the same slider reached with Tab is worked by its own keys */
    await keyIn(aud, 'Tab', { code: 'Tab', windowsVirtualKeyCode: 9 });
    await inPiece("(d.getElementById('slider').focus(), d.getElementById('slider').value = 5, true)");
    await press(aud, 'ArrowRight');
    await settle(250);
    const byTab = await inPiece("d.getElementById('slider').value"), still = await pos(aud);
    if (byTab === '6' && still.i + 1 === PIECE && still.b === 1) pass('piece keys', 'reached with Tab, the slider kept its arrows and the deck stayed put');
    else fail('piece keys', `with the slider reached by Tab, the right arrow left it on ${byTab} (from 5) and the deck on ${at(still)}`);
    await close(aud);
    }

    /* sound, refused: a window nobody has clicked, as after a reload mid-talk, plays the clip without its sound */
    const cold = await open(url + '#' + PIECE + '.2');
    await settle(400);
    await ev(cold, 'deck.next(); true');
    const clip = "document.querySelector('[data-slide=\"room-sound\"] video')";
    const moves = await until(() => ev(cold, `${clip}.currentTime > 0.2`));
    if (moves) pass('sound', `in a window nobody had clicked, the video still played (${await ev(cold, `${clip}.muted`) ? 'without its sound, which the browser refused' : 'with its sound'})`);
    else fail('sound', 'in a window nobody had clicked, the video never moved');
    await close(cold);

    /* sound: one slide's video and a looping sound, in both windows, then the slide after it */
    const a = await open(url + '#' + PIECE), p = await open(url + '#presenter-' + PIECE);
    await settle(1200);
    await click(a);                                                          // a press in the window lets it play sound
    await ev(a, `deck.go(${PIECE}, 2, 'rest'); true`);
    await settle(400);
    const media = (w) => ev(w, "JSON.stringify([...document.querySelectorAll('[data-slide=\"room-sound\"] video, [data-slide=\"room-sound\"] audio')].map((v) => ({ on: !v.paused, muted: v.muted, video: v.tagName === 'VIDEO', next: !!v.closest('.pv-next') })))").then(JSON.parse);
    const early = (await media(a)).some((v) => v.on);
    await ev(a, 'deck.next(); true');
    await until(async () => (await media(a)).every((v) => v.on));
    /* the presenter's own video plays, silent; no browser starts a sound alone there, silent or not */
    await until(async () => (await media(p)).filter((v) => !v.next && v.video).every((v) => v.on));
    const ma = await media(a), mp = await media(p);
    if (!early && ma.length === 2 && ma.every((v) => v.on && !v.muted) && mp.length === 4 && mp.every((v) => v.muted) && mp.filter((v) => !v.next && v.video).every((v) => v.on)) pass('sound', 'the room\'s window plays a slide\'s video with its sound; the presenter\'s copy plays silent');
    else fail('sound', `before the slide ${early ? 'something was already playing' : 'nothing played'}; on it the room has ${JSON.stringify(ma)}, the presenter ${JSON.stringify(mp)}`);
    await ev(a, `deck.go(${COUNT}, 1, 'play'); true`);
    await settle(700);
    const oa = await media(a), op = await media(p);
    if (oa.length && !oa.some((v) => v.on) && !op.some((v) => v.on)) pass('sound', 'leaving the slide stopped it in both windows');
    else fail('sound', `after the slide was left, still playing: ${oa.filter((v) => v.on).length} in the room, ${op.filter((v) => v.on).length} in the presenter view`);
    await close(p);

    /* count: every figure shown while the numbers arrive */
    await ev(a, `window.__shown = [...document.querySelectorAll('[data-slide="room-count"] [data-count]')].map(() => new Set());
      deck.go(${COUNT}, 1, 'play');
      (function look() { document.querySelectorAll('[data-slide="room-count"] [data-count]').forEach((el, k) => __shown[k].add(el.classList.contains('counting') ? el.lastChild.textContent : el.innerText.trim())); requestAnimationFrame(look); })(); true`);
    await settle(1900);
    const shown = await ev(a, 'JSON.stringify(__shown.map((s) => [...s]))').then(JSON.parse);
    const whole = ['2,5%', '1 600', 'Q3 2026: 40%', '1.600', '.25', '2½'], last = whole.length, unit = last + 1;
    const wrongs = whole.map((t, k) => shown[k].filter((x) => x !== t).slice(0, 3).map((x) => `"${x}" on the way to "${t}"`)).flat();
    if (!wrongs.length && shown[last].length > 3 && shown[last].includes('1,600') && shown[unit].length > 3 && shown[unit].every((x) => / m²$/.test(x))) pass('count', `${whole.join(', ')} arrived whole; 1,600 and 1,200 m² counted up`);
    else fail('count', wrongs.length ? `wrong figures shown: ${wrongs.join('; ')}` : `1,600 showed ${JSON.stringify(shown[last])}, 1,200 m² ${JSON.stringify(shown[unit])}`);

    /* touch: fingers, as the browser hears them */
    await cdp('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 }, a.sessionId);
    const finger = async (x0, y0, x1, y1) => {
      const point = (x, y) => [{ x, y, id: 1 }];
      await cdp('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: point(x0, y0) }, a.sessionId);
      for (let k = 1; k <= 6 && (x0 !== x1 || y0 !== y1); k++) { await cdp('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: point(x0 + (x1 - x0) * k / 6, y0 + (y1 - y0) * k / 6) }, a.sessionId); await sleep(20); }
      await cdp('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }, a.sessionId);
      await settle(900);
    };
    await ev(a, `deck.go(${PIECE}, 2, 'rest'); true`);
    await settle(200);
    const went = [];
    const y = 12;                                                            // a strip above the slide's own words and piece
    for (const [what, args, want] of [['a swipe right', [500, y, 800, y + 6], `${PIECE}.1`], ['a tap', [500, y, 500, y], `${PIECE}.2`], ['a swipe down', [500, y, 520, 400], `${PIECE}.2`],
      ['a second swipe right', [500, y, 800, y + 6], `${PIECE}.1`], ['a swipe left', [800, y, 500, y + 6], `${PIECE}.2`]]) {
      await finger(...args);
      const s = at(await pos(a));
      if (s !== want) went.push(`${what} left the deck on ${s}, not ${want}`);
    }
    /* a drag across something wider than its box scrolls it, and leaves the deck alone */
    await ev(a, `deck.go(${COUNT + 1}, 1, 'rest'); true`);
    await settle(200);
    const wide = await ev(a, "(() => { const r = document.getElementById('wide').getBoundingClientRect(); return { x: r.left + r.width * .8, y: r.top + 40, w: r.width * .6 }; })()");
    for (const [what, from, to] of [['left', wide.x, wide.x - wide.w], ['right', wide.x - wide.w, wide.x]]) {
      await finger(from, wide.y, to, wide.y + 2);
      const s = at(await pos(a));
      if (s !== `${COUNT + 1}.1`) went.push(`a drag ${what} across a wide table left the deck on ${s}`);
      await ev(a, `deck.go(${COUNT + 1}, 1, 'rest'); true`);
    }
    if (!went.length) pass('touch', 'a tap or a swipe left moved on, a swipe right went back a beat, a swipe down did nothing, and a drag across a wide table left the deck alone');
    else fail('touch', went.join('; '));
    await cdp('Emulation.setTouchEmulationEnabled', { enabled: false }, a.sessionId);

    /* spoken: the browser's own accessibility tree, which is what a screen reader is given */
    await cdp('Accessibility.enable', {}, a.sessionId);
    const spoken = async () => {
      const { nodes } = await cdp('Accessibility.getFullAXTree', {}, a.sessionId);
      const read = nodes.filter((n) => !n.ignored), prop = (n, name) => ((n.properties || []).find((q) => q.name === name) || { value: {} }).value.value;
      const live = read.find((n) => prop(n, 'live') === 'polite' && n.role.value !== 'status');
      const under = (n) => (n.childIds || []).map((id) => nodes.find((m) => m.nodeId === id)).filter(Boolean).map((m) => (m.role.value === 'StaticText' ? m.name.value : under(m))).join('');
      return { slides: read.filter((n) => prop(n, 'roledescription') === 'slide').map((n) => n.name.value), told: live ? under(live) : '(no live region)' };
    };
    const all = beats.length + 4, heard = [];
    for (const [n, title] of [[PIECE, 'A piece with a field'], [SOUND, 'A clip with sound'], [COUNT + 1, '7'], [COUNT, 'Counts']]) {
      await ev(a, `deck.go(${n}, 1, 'rest'); true`);
      await settle(400);
      const s = await spoken(), want = `Slide ${n} of ${all}: ${title}`;
      if (s.told !== want || s.slides.length !== 1 || s.slides[0] !== want) heard.push(`on slide ${n} the line told is "${s.told}" and the slides named are ${JSON.stringify(s.slides)}, not "${want}"`);
    }
    if (!heard.length) pass('spoken', `a screen reader is told "Slide ${COUNT} of ${all}: Counts" as the slide arrives, and finds only that slide, by the same name`);
    else fail('spoken', heard.join('; '));

    /* print: from the deck's first slide, where the planted piece near the end is not loaded */
    const mod = process.platform === 'darwin' ? { modifiers: 4 } : { modifiers: 2 };
    const printKey = Object.assign({ code: 'KeyP', windowsVirtualKeyCode: 80 }, mod);
    /* the print dialog can't be seen headless, so each new page counts the calls that would open it */
    await cdp('Target.setAutoAttach', { autoAttach: true, waitForDebuggerOnStart: true, flatten: true, filter: [{ type: 'page' }] });
    const printed = async (how) => {
      printTabs.length = 0;
      await keyIn(a, 'p', printKey);
      await until(() => printTabs.length, 4000);
      const w = printTabs[0];
      if (!w) { fail('print', `${how} opened no print view`); return; }
      tabs.push(w);
      await until(() => ev(w, 'window.__printReady === true').catch(() => false), 8000);
      const r = JSON.parse(await ev(w, "JSON.stringify({ hash: location.hash, asked: window.__prints, slides: document.querySelectorAll('.slide').length, pieces: window.__drawn })"));
      const want = await ev(a, 'DECK.slides.filter((s) => s.piece).length');
      if (r.asked === 1 && r.slides === all && r.pieces.length === want && r.pieces.every(Boolean) && r.hash === '#print') pass('print', `${how} opened the print view: ${r.slides} slides, ${want} live piece${want === 1 ? '' : 's'} drawn, then the print dialog`);
      else fail('print', `${how} opened ${r.hash} with ${r.slides} of ${all} slides, ${r.pieces.filter(Boolean).length} of ${want} live pieces drawn, and asked for the print dialog ${r.asked} time(s)`);
      await close(w);
    };
    await ev(a, "deck.go(1, 1, 'rest'); true");
    await click(a, 640, 8);
    await printed(process.platform === 'darwin' ? 'Cmd-P' : 'Ctrl-P');
    if (!piece.own) return;
    await ev(a, `deck.go(${PIECE}, 1, 'rest'); true`);
    await settle(400);
    await ev(a, "(() => { const d = document.querySelector('.slide.current iframe').contentDocument; d.getElementById('field').focus(); return true; })()");
    await printed('the same keys in a live piece');
  } finally {
    try { await cdp('Target.setAutoAttach', { autoAttach: false, waitForDebuggerOnStart: false, flatten: true }); } catch (e) { /* closed */ }
    server.close();
    for (const t of tabs) await close(t);
    rmSync(copy, { recursive: true, force: true });
  }
}
const printTabs = [];                   // print views opened by a key, stopped before their scripts so print() can be counted
async function onPrintTab({ sessionId, targetInfo }) {
  await cdp('Page.enable', {}, sessionId);
  await cdp('Page.addScriptToEvaluateOnNewDocument', { source: `window.__prints = 0; window.__drawn = [];
    window.print = () => { window.__prints++; window.__drawn = [...document.querySelectorAll('iframe')].map((f) => !!(f.contentDocument && f.contentDocument.body && f.contentDocument.body.children.length)); };` }, sessionId);
  await cdp('Runtime.runIfWaitingForDebugger', {}, sessionId);
  printTabs.push({ targetId: targetInfo.targetId, sessionId });
}

/* ---- the deck hosted, as a claude.ai Artifact shows it ----
   A host page on another site (localhost) puts the deck in a frame and hands it only its own # part,
   never its ?query, adding a query of its own the deck must keep. The deck is answered from its folder
   at https://deck.test/, a site of its own as an Artifact's files are (a deck on this machine's own
   server counts as a local preview, never hosted). Like a claude.ai Artifact's frame, the host passes
   on no referrer, allows copying to the clipboard, and keeps any window it opens in its sandbox; it
   refuses pop-ups unless ?popups=1 and full screen always. */
async function hosted(beats) {
  const deckAt = 'https://deck.test/index.html?host-token=a%2Fb';
  onPaused = (p) => answer(p, fromFolder(DECK, p.request.url));
  await cdp('Fetch.enable', { patterns: [{ urlPattern: 'https://deck.test/*' }] });
  const page = `<!doctype html><meta charset="utf-8"><title>host</title>
<style>html,body{margin:0;height:100%}iframe{display:block;border:0;width:100%;height:100%}</style>
<iframe></iframe><script>
  const f = document.querySelector('iframe');
  const popups = new URLSearchParams(location.search).get('popups') === '1';
  f.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-forms allow-pointer-lock' + (popups ? ' allow-popups' : ''));
  f.setAttribute('referrerpolicy', 'no-referrer');
  f.setAttribute('allow', 'clipboard-write');
  f.src = ${JSON.stringify(deckAt)} + location.hash;
</script>`;
  const hostServer = http.createServer((req, res) => { res.writeHead(200, { 'content-type': 'text/html' }); res.end(page); });
  await new Promise((r) => hostServer.listen(0, '127.0.0.1', r));
  const host = `http://localhost:${hostServer.address().port}/`;
  try {
    /* hosted: the presenter view opened first, then the audience */
    const presHost = await openWindow(host + '#presenter-1', { focus: false });
    const pf = await frameOf(presHost);
    const audHost = await openWindow(host + '#1', { focus: false });
    const af = await frameOf(audHost);
    if (!pf || !af) { fail('hosted', 'the deck did not load inside the host page'); return; }
    await settle(1500);
    const pRole = await ev(pf, "document.body.classList.contains('presenter')");
    const aRole = await ev(af, "document.body.classList.contains('presenter')");
    if (pRole && !aRole) pass('hosted', 'the host link ending #presenter-1 opened the presenter view; #1 the audience view');
    else fail('hosted', `the host link ending #presenter-1 opened ${pRole ? 'the presenter' : 'the audience'} view; #1 opened ${aRole ? 'the presenter' : 'the audience'} view`);

    /* keys: the hint, the click that gives focus, then a real key press */
    const hinted = await ev(af, "document.querySelector('.hint') ? document.querySelector('.hint').classList.contains('open') : false");
    await click(audHost);
    await settle(300);
    const k1 = await pos(af);
    const hintGone = await ev(af, "!document.querySelector('.hint') || !document.querySelector('.hint').classList.contains('open')");
    await press(audHost, 'ArrowRight');
    await settle(400);
    const k2 = await pos(af), kp = await pos(pf);
    if (hinted && hintGone && k1.mode === 'start') pass('keys', 'the line "click once" showed until the click, and the click that gave focus left slide 1 waiting');
    else fail('keys', `line shown at first ${hinted}, gone after the click ${hintGone}; after the click the deck is on ${at(k1)} in mode ${k1.mode}`);
    if (k2.mode === 'play' && k2.i === 0 && kp.mode === 'play' && kp.i === 0 && kp.b === k2.b) pass('keys', 'after that click a real key press played the first beat, and the presenter followed');
    else fail('keys', `after a key press the audience is on ${at(k2)} (${k2.mode}), the presenter on ${at(kp)} (${kp.mode})`);

    /* hosted: in step across the two tabs, and the addresses written */
    let bad = 0;
    for (let k = 0; k < Math.min(4, beats.reduce((a, n) => a + n, 0) - 1); k++) {
      await ev(pf, 'deck.next()');
      for (let w = 0; w < 50 && await ev(pf, 'deck.pressWill()') === 'finish'; w++) await sleep(100);
      await settle(300);
      const p = await pos(pf), a = await pos(af);
      if (p.i !== a.i || p.b !== a.b) { bad++; fail('hosted', `after a press the presenter is on ${at(p)}, the audience on ${at(a)}`); }
    }
    const multi = beats.findIndex((n) => n > 1);
    if (multi >= 0) { await ev(pf, `deck.go(${multi + 1}, 2, 'rest')`); await settle(1300); }
    const ph = await ev(pf, 'location.hash'), ah = await ev(af, 'location.hash');
    if (!bad) pass('hosted', 'the presenter and audience tabs stayed in step press by press');
    if (/^#presenter-\d+(-\d+)?$/.test(ph) && /^#\d+(-\d+)?$/.test(ah)) pass('hosted', `the deck writes addresses a host keeps: ${ph} and ${ah}`);
    else fail('hosted', `the deck wrote ${ph} and ${ah}; a host keeps only letters, digits and hyphens after the #`);

    /* refused: P with pop-ups refused, F with full screen refused, E */
    const before = (await pages()).length;
    await press(audHost, 'p');
    await settle(400);
    const tP = await toastText(af);
    if (tP.includes('#presenter') && (await pages()).length === before) pass('refused', 'P with pop-ups refused says to open the link with #presenter in a second tab');
    else fail('refused', `P with pop-ups refused shows "${tP}"; pages ${before} before, ${(await pages()).length} after`);
    const second = await openWindow(host + '#presenter-1', { focus: false });
    await frameOf(second);
    await settle(800);
    const tAfter = await toastText(af);
    if (!tAfter) pass('refused', 'the notice closed once a presenter tab was opened');
    else fail('refused', `a presenter tab opened, and the audience still shows "${tAfter}"`);
    await cdp('Target.closeTarget', { targetId: second.targetId });
    await ev(af, "document.querySelector('.toast').classList.remove('open')");
    await press(audHost, 'f');
    await settle(400);
    const tF = await toastText(af), fsNow = await ev(af, '!!document.fullscreenElement');
    const control = await ev(af, "!!document.querySelector('.controls [data-do=\"fullscreen\"]') && !!document.querySelector('.controls [data-do=\"presenter\"]')");
    if (!fsNow && /full screen/i.test(tF) && control) pass('refused', 'F with full screen refused names the browser\'s own full screen; the visible controls are there');
    else fail('refused', `F with full screen refused: notice "${tF}", controls ${control}`);
    await ev(af, "document.querySelector('.toast').classList.remove('open')");
    /* a browser that offers full screen but never answers the request (seen in an embedded browser) */
    await ev(af, `window.__fs = Element.prototype.requestFullscreen;
      Object.defineProperty(document, 'fullscreenEnabled', { configurable: true, get: () => true });
      Element.prototype.requestFullscreen = () => new Promise(() => {}); true`);
    await press(audHost, 'f');
    await settle(2600);
    const tSilentF = await toastText(af);
    if (/full screen/i.test(tSilentF)) pass('refused', 'F when the browser never answers shows the same notice shortly after');
    else fail('refused', `2.6 s after F, with the browser never answering, the notice says "${tSilentF}"`);
    await ev(af, `delete document.fullscreenEnabled; Element.prototype.requestFullscreen = window.__fs;
      document.querySelector('.toast').classList.remove('open'); true`);
    await press(audHost, 'e');
    await settle(400);
    const tE = await toastText(af);
    if (/folder/.test(tE) && (await pages()).length === before) pass('refused', 'E says printing works from the deck\'s folder and opens nothing');
    else fail('refused', `E shows "${tE}"; pages ${before} before, ${(await pages()).length} after`);
    await ev(af, "document.querySelector('.toast').classList.remove('open')");
    for (const type of ['rawKeyDown', 'keyUp']) await cdp('Input.dispatchKeyEvent', { type, key: 'p', code: 'KeyP', windowsVirtualKeyCode: 80, modifiers: 2 }, audHost.sessionId);
    await settle(400);
    const tCP = await toastText(af);
    if (/folder/.test(tCP) && (await pages()).length === before) pass('refused', 'Ctrl-P says the same and opens nothing');
    else fail('refused', `Ctrl-P shows "${tCP}"; pages ${before} before, ${(await pages()).length} after`);
    const helpE = await ev(af, "document.querySelector('.help').textContent");
    if (/folder only/.test(helpE)) pass('refused', 'the key list says print is for the deck\'s folder');
    else fail('refused', 'the key list still offers print from a hosted link');

    /* popup: P with pop-ups allowed, as a claude.ai Artifact allows them to its owner: a window opened
       from there comes up broken, so the deck opens none and shows the notice instead */
    const popHost = await openWindow(host + '?popups=1#1', { focus: false });
    const of = await frameOf(popHost);
    await settle(1500);
    await click(popHost);
    await settle(200);
    const seen = new Set((await pages()).map((t) => t.targetId));
    const opened = async () => { await sleep(1500); return (await pages()).filter((t) => !seen.has(t.targetId)).length; };
    await press(popHost, 'p');
    const nP = await opened(), tPop = await toastText(of);
    const copyNone = await ev(of, "!document.querySelector('.toast .toast-copy')");
    if (!nP && tPop.includes('#presenter') && copyNone) pass('popup', 'P with pop-ups allowed opened no window and said to open the link with #presenter in a second tab');
    else fail('popup', `P with pop-ups allowed opened ${nP} window(s); notice "${tPop}"`);
    await ev(of, "document.querySelector('.toast').classList.remove('open'); document.querySelector('.controls [data-do=\"presenter\"]').click(); true");
    const nB = await opened(), tB = await toastText(of);
    if (!nB && tB.includes('#presenter')) pass('popup', 'the Presenter view button opened no window and showed the same notice');
    else fail('popup', `the Presenter view button opened ${nB} window(s); notice "${tB}"`);
    /* a host that passes its own Artifact link on: the notice shows it, never its ?sk= share key, and one click copies it */
    const link = 'https://claude.ai/artifact/test-id#presenter';
    await cdp('Browser.grantPermissions', { permissions: ['clipboardReadWrite', 'clipboardSanitizedWrite'], origin: 'https://deck.test' });
    await cdp('Browser.grantPermissions', { permissions: ['clipboardReadWrite', 'clipboardSanitizedWrite'], origin: host.replace(/\/$/, '') });
    await ev(of, "document.querySelector('.toast').classList.remove('open'); Object.defineProperty(document, 'referrer', { configurable: true, get: () => 'https://claude.ai/artifact/test-id?sk=private-key' }); true");
    await press(popHost, 'p');
    await settle(400);
    const nL = (await pages()).filter((t) => !seen.has(t.targetId)).length;
    const shown = await ev(of, "(document.querySelector('.toast .toast-link') || {}).textContent || ''");
    const box = await ev(of, "(() => { const b = document.querySelector('.toast .toast-copy'); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()");
    if (box) { await click(popHost, box.x, box.y); await settle(500); }
    const label = box ? await ev(of, "document.querySelector('.toast .toast-copy').textContent") : '(no Copy button)';
    let pasted = '';
    try { pasted = await ev(popHost, 'navigator.clipboard.readText()'); } catch (e) { pasted = '(could not read: ' + e.message + ')'; }
    if (!nL && shown === link && label === 'Copied' && pasted === link) pass('popup', 'with the Artifact link known, the notice showed it without its ?sk= key and one click copied it');
    else fail('popup', `with the Artifact link known: ${nL} window(s), link shown "${shown}", button "${label}", clipboard "${pasted}"`);
    /* only the tested link form counts as the deck's own: a claude.ai/code/artifact/ link is never shown */
    await ev(of, "document.querySelector('.toast').classList.remove('open'); Object.defineProperty(document, 'referrer', { configurable: true, get: () => 'https://claude.ai/code/artifact/code-test-1' }); true");
    await press(popHost, 'p');
    await settle(400);
    const codeShown = await ev(of, "(document.querySelector('.toast .toast-link') || {}).textContent || ''"), codeNotice = await toastText(of);
    if (!codeShown && codeNotice.includes('#presenter')) pass('popup', 'a claude.ai/code/artifact/ link, an untested form, is not taken as the deck\'s own: the notice names no link');
    else fail('popup', `with a claude.ai/code/artifact/ link passed on, the notice shows the link "${codeShown}"`);
    await ev(of, "delete document.referrer; true");
  } finally {
    hostServer.close();
    try { await cdp('Fetch.disable'); } catch (e) { /* closed */ }
    onPaused = null;
  }
}

/* ---- the deck from its folder, shown inside another page, as an editor's or an app's preview pane
   shows a local file: framed, but not hosted, from this machine's own server and from file: ----
     preview    no hosted controls, no "click once" line, the key list offers printing, E opens the
                print view, and the deck writes #2.2 (not the hosted #2-2) */
async function preview(port) {
  const frame = (src) => `<!doctype html><meta charset="utf-8"><title>preview pane</title>
<style>html,body{margin:0;height:100%}iframe{display:block;border:0;width:100%;height:100%}</style>
<iframe src="${src}"></iframe>`;
  const LOOK = `JSON.stringify({ controls: !!document.querySelector('.controls'), hint: !!document.querySelector('.hint.open'),
      print: /Every slide, ready to print/.test(document.querySelector('.help').textContent) })`;
  const verdict = (where, seen, extra = '') => {
    const bad = [seen.controls && 'the hosted controls show', seen.hint && 'the "click once" line shows',
      !seen.print && 'the key list says print works only from the folder', extra].filter(Boolean);
    if (!bad.length) pass('preview', `a deck ${where}, framed as a preview pane shows it, behaves as from its folder: no hosted controls or line, the key list offers printing`);
    else fail('preview', `a deck ${where}, framed as a preview pane shows it: ${bad.join('; ')}`);
  };

  /* this machine's own server, framed by a page on another local address */
  const hostServer = http.createServer((req, res) => { res.writeHead(200, { 'content-type': 'text/html' }); res.end(frame(`http://127.0.0.1:${port}/index.html#1`)); });
  await new Promise((r) => hostServer.listen(0, '127.0.0.1', r));
  const tabs = [];
  try {
    const win = await openWindow(`http://localhost:${hostServer.address().port}/`, { focus: false });
    tabs.push(win);
    const f = await frameOf(win);
    if (!f) { fail('preview', 'the deck did not load inside the preview page'); return; }
    await settle(1200);
    const seen = JSON.parse(await ev(f, LOOK));
    await ev(f, "deck.go(2, 2, 'rest'); true");
    await settle(300);
    const hash = await ev(f, 'location.hash');
    await click(win);
    await settle(300);
    const before = new Set((await pages()).map((t) => t.targetId));
    await press(win, 'e');
    let printTab = null;
    for (let k = 0; k < 30 && !printTab; k++) { await sleep(100); printTab = (await pages()).find((t) => !before.has(t.targetId)); }
    if (printTab) tabs.push(printTab);
    const notice = await toastText(f);
    const extra = [hash.startsWith('#2.2') ? '' : `the deck wrote ${hash}, the hosted form`,
      printTab && /#print$/.test(printTab.url) ? '' : `E opened ${printTab ? '"' + printTab.url + '"' : 'nothing'}${notice ? ' and said "' + notice + '"' : ''}`].filter(Boolean).join('; ');
    verdict('on this machine\'s own server', seen, extra);
    if (!extra) pass('preview', `there, E opened the print view (${printTab.url.split('/').pop()}) and the deck wrote ${hash}`);
  } finally {
    hostServer.close();
    for (const t of tabs) { try { await cdp('Target.closeTarget', { targetId: t.targetId }); } catch (e) { /* gone */ } }
  }

  /* file:, framed by a page in another folder; read through the frame's own isolated world, since a
     file: frame isn't a target of its own */
  const dir = tempDir('deck-preview-');
  try {
    writeFileSync(join(dir, 'pane.html'), frame(pathToFileURL(join(DECK, 'index.html')).href + '#1'));
    const win = await openWindow(pathToFileURL(join(dir, 'pane.html')).href, { focus: false });
    let seen = null, world = null;
    for (let k = 0; k < 50 && !seen; k++) {
      await sleep(100);
      try {
        if (!world) {
          const tree = await cdp('Page.getFrameTree', {}, win.sessionId);
          const child = (tree.frameTree.childFrames || [])[0];
          if (!child || !child.frame.url.startsWith('file:')) continue;
          world = (await cdp('Page.createIsolatedWorld', { frameId: child.frame.id, worldName: 'preview-check' }, win.sessionId)).executionContextId;
        }
        const r = await cdp('Runtime.evaluate', { expression: `document.querySelector('.stage') && document.querySelector('.help') ? ${LOOK} : ''`, contextId: world, returnByValue: true }, win.sessionId);
        if (r.result && r.result.value) seen = JSON.parse(r.result.value);
      } catch (e) { world = null; /* still loading: the frame's document was replaced */ }
    }
    await settle(800);
    if (!seen) fail('preview', 'the deck did not load from file: inside the preview page');
    else verdict('opened from its folder (file:)', seen);
    await cdp('Target.closeTarget', { targetId: win.targetId });
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}
/* ---- the deck hosted with its own Artifact link written in, as /publish leaves it ----
   A copy of the deck carries <meta name="artifact-link" content="https://claude.ai/artifact/test-id">.
   The browser answers every https://claude.ai/ address itself with a host page like the one above that
   frames the copy, so a tab the deck's link opens lands on the same kind of host, and the tabs share
   one host site as two claude.ai tabs do. The copy's own files are answered the same way, at
   https://deck.test/ (Chrome won't let an https page frame this machine's own server). ?nopopups=1
   makes the host refuse pop-ups. Like claude.ai, the host catches a click on a link that opens a new
   tab before the deck sees it, and opens the tab itself, so the deck can't cancel such a click. Real
   claude.ai opens that tab outside the Artifact's sandbox; this host lets it keep the sandbox, which
   is stricter. */
async function linked() {
  const LINK = 'https://claude.ai/artifact/test-id';
  const copy = tempDir('deck-linked-');
  const tabs = [];
  try {
    cpSync(DECK, copy, { recursive: true });
    const idx = join(copy, 'index.html');
    writeFileSync(idx, readFileSync(idx, 'utf8').replace(/<head>/i, `<head>\n<meta name="artifact-link" content="${LINK}">`));
    const page = (popups) => `<!doctype html><meta charset="utf-8"><title>host</title>
<style>html,body{margin:0;height:100%}iframe{display:block;border:0;width:100%;height:100%}</style>
<iframe></iframe><script>
  const f = document.querySelector('iframe');
  f.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-forms allow-pointer-lock${popups ? ' allow-popups' : ''}');
  f.setAttribute('referrerpolicy', 'no-referrer');
  f.setAttribute('allow', 'clipboard-write');
  f.src = 'https://deck.test/index.html?host-token=a%2Fb' + location.hash;
</script>`;
    onPaused = (p) => {
      const u = new URL(p.request.url);
      answer(p, u.hostname === 'deck.test' ? fromFolder(copy, p.request.url)
        : { code: 200, type: 'text/html', body: Buffer.from(page(u.searchParams.get('nopopups') !== '1')) });
    };
    await cdp('Fetch.enable', { patterns: [{ urlPattern: 'https://claude.ai/*' }, { urlPattern: 'https://deck.test/*' }] });

    const CATCH = `document.addEventListener('click', (e) => {
        const a = e.target.closest && e.target.closest('a[href]');
        if (a && a.target === '_blank') { e.preventDefault(); window.open(a.href, '_blank'); }
      }, true); true`;
    const caught = async (frame) => { if (frame) await ev(frame, CATCH); return frame; };
    const open = async (url) => { const t = await openWindow(url, { focus: false }); tabs.push(t); return { tab: t, frame: await caught(await frameOf(t)) }; };
    const newTab = async (seen, ms = 3000) => {
      for (let k = 0; k < ms / 100; k++) {
        const t = (await pages()).find((x) => !seen.has(x.targetId));
        if (t) { await sleep(300); return (await pages()).find((x) => x.targetId === t.targetId) || t; }
        await sleep(100);
      }
      return null;
    };
    const adopt = async (t) => {
      const { sessionId } = await cdp('Target.attachToTarget', { targetId: t.targetId, flatten: true });
      const tab = { targetId: t.targetId, sessionId };
      tabs.push(tab);
      return { tab, frame: await caught(await frameOf(tab)) };
    };
    const opened = async (seen) => { await sleep(1000); return (await pages()).filter((t) => !seen.has(t.targetId)).length; };
    const ids = async () => new Set((await pages()).map((t) => t.targetId));
    const roleOf = (f) => ev(f, "document.body.classList.contains('presenter') ? 'presenter' : 'audience'");
    const closeAll = async () => { while (tabs.length) { try { await cdp('Target.closeTarget', { targetId: tabs.pop().targetId }); } catch (e) { /* gone */ } } await settle(500); };
    const inStep = async (driver, follower) => {
      await ev(driver, 'deck.next()');
      for (let w = 0; w < 50 && await ev(driver, 'deck.pressWill()') === 'finish'; w++) await sleep(100);
      await settle(700);
      const d = await pos(driver), f = await pos(follower);
      return d.i === f.i && d.b === f.b && (d.i > 0 || d.b > 1 || d.mode === 'play') ? '' : `the driving tab is on ${at(d)} (${d.mode}), the other on ${at(f)}`;
    };

    /* the audience tab, pop-ups allowed: the visible control, then P */
    const A = await open(LINK + '#1');
    if (!A.frame) { fail('linked', 'the copy with its link written in did not load inside the stand-in claude.ai'); return; }
    await settle(1500);
    const ctl = await ev(A.frame, "(() => { const a = document.querySelector('.controls a[data-do=\"presenter\"]'); return a ? { href: a.href, target: a.target } : null; })()");
    if (ctl && ctl.href === LINK + '#presenter' && ctl.target === '_blank') pass('linked', `the Presenter view control is a real link to ${ctl.href}, opening a new tab`);
    else fail('linked', `the Presenter view control is ${ctl ? `a link to "${ctl.href}" (target "${ctl.target}")` : 'not a link'}`);
    const help = await ev(A.frame, "document.querySelector('.help').textContent");
    if (/Presenter view, in a new tab/.test(help)) pass('linked', 'the key list says P opens the presenter view in a new tab');
    else fail('linked', 'the key list does not say P opens the presenter view in a new tab');
    await click(A.tab);
    await settle(200);
    let seen = await ids();
    await press(A.tab, 'p');
    const t1 = await newTab(seen);
    if (!t1) fail('linked', 'P opened no tab');
    else {
      const n1 = await opened(seen);
      const P = await adopt(t1);
      await settle(1500);
      const role = P.frame ? await roleOf(P.frame) : '(no deck)';
      const off = P.frame ? await inStep(P.frame, A.frame) : 'no deck in the new tab';
      const left = await toastText(A.frame);
      if (n1 === 1 && t1.url === LINK + '#presenter' && role === 'presenter' && !off && !left) pass('linked', `P opened ${t1.url} in one new tab: the presenter view, in step, and the audience's notice closed`);
      else fail('linked', `P opened ${n1} tab(s), "${t1.url}" as the ${role} view; ${off || 'in step'}; audience notice "${left}"`);
      /* P again, with the presenter tab open: no second presenter tab */
      seen = await ids();
      await press(A.tab, 'p');
      const again = await opened(seen), said = await toastText(A.frame);
      if (!again && /already open/.test(said)) pass('linked', 'P again, with the presenter tab open, opened no second tab and said it is already open');
      else fail('linked', `P again, with the presenter tab open, opened ${again} tab(s); notice "${said}"`);
      await cdp('Target.closeTarget', { targetId: P.tab.targetId });
      tabs.splice(tabs.indexOf(P.tab), 1);
      await settle(3500);              // the closed presenter tab no longer counts as open
    }
    const box = await ev(A.frame, "(() => { const r = document.querySelector('.controls a').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()");
    await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: box.x, y: box.y }, A.tab.sessionId);
    await settle(200);
    seen = await ids();
    await click(A.tab, box.x, box.y);
    const t2 = await newTab(seen);
    const n2 = await opened(seen);
    if (t2) tabs.push({ targetId: t2.targetId });
    if (t2 && n2 === 1 && t2.url === LINK + '#presenter') pass('linked', 'a click on the Presenter view control opened it in one new tab');
    else fail('linked', `a click on the Presenter view control opened ${n2} tab(s)${t2 ? ', "' + t2.url + '"' : ''}`);
    await closeAll();

    /* the presenter tab opened first: O opens the audience from the link, in step */
    const P = await open(LINK + '#presenter-1');
    await settle(1500);
    const where = await ev(P.frame, "(() => { const r = document.querySelector('.pv-upnext').getBoundingClientRect(); return { x: r.left + 4, y: r.top + r.height / 2 }; })()");
    await click(P.tab, where.x, where.y);
    await settle(200);
    seen = await ids();
    await press(P.tab, 'o');
    const t3 = await newTab(seen);
    if (!t3) fail('linked', 'O in a presenter tab opened first opened no tab');
    else {
      const A2 = await adopt(t3);
      await settle(1500);
      const role = A2.frame ? await roleOf(A2.frame) : '(no deck)';
      const off = A2.frame ? await inStep(P.frame, A2.frame) : 'no deck in the new tab';
      if (t3.url === LINK && role === 'audience' && !off && await opened(seen) === 1) pass('linked', `a presenter tab opened first: O opened ${t3.url} as the audience view, in step`);
      else fail('linked', `a presenter tab opened first: O opened "${t3.url}" as the ${role} view; ${off || 'in step'}`);
    }
    await closeAll();

    /* pop-ups refused: nothing opens, and the notice keeps the link until a presenter tab opens */
    const R = await open(LINK + '?nopopups=1#1');
    await settle(1500);
    await click(R.tab);
    await settle(200);
    seen = await ids();
    await press(R.tab, 'p');
    const t4 = await newTab(seen, 1500);
    const shown = await ev(R.frame, "(document.querySelector('.toast.open .toast-link') || {}).textContent || ''");
    const copyBtn = await ev(R.frame, "!!document.querySelector('.toast.open .toast-copy')");
    if (!t4 && shown === LINK + '#presenter' && copyBtn) pass('linked', 'with pop-ups refused, P opened nothing and the notice kept the presenter link, with Copy link');
    else fail('linked', `with pop-ups refused: ${t4 ? 'a tab opened' : 'no tab'}, notice link "${shown}", copy button ${copyBtn}`);
    await open(LINK + '?nopopups=1#presenter-1');
    await settle(1000);
    const after = await toastText(R.frame);
    if (!after) pass('linked', 'the notice closed once a presenter tab was opened by hand');
    else fail('linked', `a presenter tab opened, and the audience still shows "${after}"`);
  } finally {
    for (const t of tabs) { try { await cdp('Target.closeTarget', { targetId: t.targetId }); } catch (e) { /* gone */ } }
    try { await cdp('Fetch.disable'); } catch (e) { /* closed */ }
    onPaused = null;
    rmSync(copy, { recursive: true, force: true });
  }
}
main().catch((e) => { fail('run', e.message); report(); });
