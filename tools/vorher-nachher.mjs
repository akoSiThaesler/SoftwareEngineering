// Vorher-Nachher screenshots for docs/ux/vorher-nachher.md: drives v1 and v2 of the prototype into the same state and clips both to the same region.
// v1 = commit 2d8b39e (23.11.2026), read with `git show` into a temp folder. v2 = docs/app/ of the working tree.
// Needs: Node 18+, `npm install playwright`, git, network access (v1 still loads its fonts from Google; v2 uses the files in docs/app/fonts).
// Usage:  node tools/vorher-nachher.mjs [repo path]          (default: the repo this file lives in)
// Output: <repo>/docs/ux/img/vn/<id>-vorher.png and <id>-nachher.png for CW03, CW04, AB (term "Box" vs "Lagerabteil"), F1, RD (redesign); each pair uses the same clip rectangle for v1 and v2.
//         The fixed tab bar (about 64-72 px at the bottom of the 664 px viewport) is left out of every clip, so no pair shows a second change (CW09).
// Env:    V1_PORT (default 47922), V2_PORT (default 47923), V1_COMMIT (default 2d8b39e), VN_TMP (default a temp folder).
import { chromium } from 'playwright';
import { createServer } from 'node:http';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, writeFileSync, readFileSync, existsSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve, dirname, extname, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = resolve(process.argv[2] || join(dirname(fileURLToPath(import.meta.url)), '..'));
const COMMIT = process.env.V1_COMMIT || '2d8b39e';
const PORTS = { 1: Number(process.env.V1_PORT || 47922), 2: Number(process.env.V2_PORT || 47923) };
const OUT = join(REPO, 'docs/ux/img/vn');
const VIEW = { width: 390, height: 664 }; // iPhone Safari with its bars showing

// v1 into a temp folder (no git state is changed).
const TMP = mkdtempSync(join(process.env.VN_TMP || tmpdir(), 'vn-'));
mkdirSync(join(TMP, 'v1'), { recursive: true });
writeFileSync(join(TMP, 'v1/index.html'), execFileSync('git', ['-C', REPO, 'show', COMMIT + ':docs/app/index.html'], { maxBuffer: 1 << 26 }));
mkdirSync(OUT, { recursive: true });

const MIME = { '.html': 'text/html; charset=utf-8', '.woff2': 'font/woff2', '.txt': 'text/plain' };
const serve = (root, port) => new Promise((ok) => {
  const s = createServer((req, res) => {
    let p = normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname));
    if (p.endsWith('/')) p += 'index.html';
    const f = join(root, p);
    if (!f.startsWith(root + '/') || !existsSync(f) || !statSync(f).isFile()) { res.writeHead(404).end(); return; }
    res.writeHead(200, { 'content-type': MIME[extname(f)] || 'application/octet-stream' }).end(readFileSync(f));
  }).listen(port, '127.0.0.1', () => ok(s));
});
const servers = [await serve(join(TMP, 'v1'), PORTS[1]), await serve(join(REPO, 'docs/app'), PORTS[2])];

// Dates are relative to today, typed as the version expects: v1 has a native date field (ISO), v2 a text field (TT.MM.JJJJ).
const d = new Date(); d.setDate(d.getDate() + 30);
const ISO = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const DATE = (v) => (v === 1 ? ISO : ISO.split('-').reverse().join('.'));

const browser = await chromium.launch();
const written = [];

// One case: for each version a fresh context (empty localStorage), steps to the state, then a clip in viewport coordinates.
// clip(page) returns { y, h }: the same height for both versions, the top anchored on an element of that version.
async function run(id, steps, clip) {
  for (const v of [1, 2]) {
    const ctx = await browser.newContext({ viewport: VIEW, deviceScaleFactor: 2, locale: 'de-CH', reducedMotion: 'reduce' });
    const page = await ctx.newPage();
    const errs = [];
    page.on('pageerror', (e) => errs.push(String(e).split('\n')[0]));
    await page.addInitScript(() => { document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = '*{animation:none !important;transition:none !important;caret-color:transparent !important}'; document.head.appendChild(s); }); });
    const base = 'http://127.0.0.1:' + PORTS[v] + '/';
    const api = { base, v, DATE: DATE(v) };
    await steps(page, api);
    await page.evaluate(() => document.fonts.ready);
    const fontOk = await page.evaluate(() => document.fonts.check('600 16px Barlow'));
    await page.waitForTimeout(250);
    const { y, h } = await clip(page, v);
    const file = join(OUT, id + (v === 1 ? '-vorher.png' : '-nachher.png'));
    const y0 = Math.max(0, Math.min(y, VIEW.height - h));
    await page.screenshot({ path: file, clip: { x: 0, y: y0, width: VIEW.width, height: h } });
    written.push(file);
    console.log(id + ' v' + v + ': ' + file.replace(REPO + '/', '') + ' clip y=' + Math.round(y0) + ' h=' + h + ' fonts=' + (fontOk ? 'Barlow' : 'FALLBACK') + (errs.length ? ' pageerrors=' + errs.join(' | ') : ''));
    await ctx.close();
  }
}

const goto = async (page, a, q = '') => { await page.goto(a.base + q, { waitUntil: 'load' }); await page.evaluate(() => document.fonts.ready); };
const click = (page, sel) => page.click(sel);
const top = (page, sel) => page.$eval(sel, (e) => e.getBoundingClientRect().top);
const scrollTo = async (page, sel, at) => { const t = await top(page, sel); await page.evaluate((dy) => window.scrollBy(0, dy), t - at); await page.waitForTimeout(150); };

// CW03: Box 1 = L, Box 2 with own dimensions 1.8 x 1.0 x 2.0. v1 shows no sum, v2 shows "Gewählt: 13.6 m³".
await run('CW03', async (page, a) => {
  await goto(page, a);
  await click(page, '[data-act="size"][data-i="0"][data-id="L"]');
  await click(page, '[data-act="add"]');
  await click(page, '[data-act="own"][data-i="1"]');
  for (const [k, val] of [['l', '1.8'], ['b', '1.0'], ['h', '2.0']]) await page.fill('[data-i="1"][data-k="' + k + '"]', val);
  await scrollTo(page, '.dims', 250);
}, () => ({ y: 60, h: 536 }));

// CW04: shared link 14.0 m³ need, Box 1 = 2.0 x 2.0 x 2.5, Box 2 = 1.8 x 1.0 x 2.0 (13.6 m³, "Passt nicht, knapp").
await run('CW04', async (page, a) => {
  await goto(page, a, '?n=14.0&b=2.0x2.0x2.5_1.8x1.0x2.0');
  await page.waitForSelector('.note');
  await scrollTo(page, '.note', 110);
}, async (page) => ({ y: Math.max(0, (await top(page, ".note")) - 24), h: 260 }));

// AB: the start screen with the size cards. v1 calls the rented unit "Box" and draws isometric boxes, v2 says "Lagerabteil" and draws roller-door units.
await run('AB', async (page, a) => {
  await goto(page, a);
  await scrollTo(page, '[data-act="size"][data-i="0"][data-id="S"]', 230);
}, () => ({ y: 60, h: 536 }));

// F1: the volume API answers with a string instead of a number. v1 hangs on "Wird geprüft …", v2 offers a retry.
await run('F1', async (page, a) => {
  await goto(page, a);
  await click(page, '[data-act="size"][data-i="0"][data-id="L"]');
  await page.evaluate(() => { window.apiVolume = () => Promise.resolve({ volume: '13.98' }); });
  await click(page, '[data-act="check"]');
  await page.waitForTimeout(2500);
  await page.evaluate(() => window.scrollTo(0, 0));
}, () => ({ y: 190, h: 406 })); // same rectangle in both versions: the top of the start screen above the bottom bar

// RD (redesign): the same result for 13.6 m³ (need 14.0, Box 1 = 2.0 x 2.0 x 2.5, Box 2 = 1.8 x 1.0 x 2.0), top of the screen down to the bottom bar.
await run('RD', async (page, a) => {
  await goto(page, a, '?n=14.0&b=2.0x2.0x2.5_1.8x1.0x2.0');
  await page.waitForSelector('.note');
  await page.evaluate(() => window.scrollTo(0, 0));
}, () => ({ y: 0, h: 596 }));

await browser.close();
servers.forEach((s) => s.close());
console.log('Done: ' + written.length + ' PNGs in ' + OUT.replace(REPO + '/', '') + ' (v1 from ' + COMMIT + ', repo ' + REPO + ')');
