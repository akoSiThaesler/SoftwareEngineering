// Live-API check: app served by the Docker stack (api/docker-compose.yml: Caddy + math-formulas), ?demo&api=live.
// No interception: every volume comes from math-formulas through Caddy. Mode 'down' expects the api container stopped.
import { chromium } from 'playwright';
const BASE = process.env.BASE_URL, MODE = process.argv[2] || 'up';
const browser = await chromium.launch();
const page = await (await browser.newContext({ viewport: { width: 390, height: 844 } })).newPage();
let hits = 0; const log = [];
if (process.env.INTERCEPT) await page.route('**/lagerraum-api/**', async (route) => {
  hits++;
  if (MODE === 'down') return route.fulfill({ status: 502, body: 'bad gateway' });
  const r = await fetch('http://127.0.0.1:18888/v1/cuboid/volume', { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: 'Basic cmVzdFVzZXI6Y2hhbmdlaXQ=' }, body: route.request().postData() });
  const body = await r.text(); log.push(route.request().postData() + ' -> ' + body);
  route.fulfill({ status: r.status, contentType: 'application/json', headers: { 'Access-Control-Allow-Origin': '*' }, body });
});
const START = 'Passt dein Hausrat ins Lagerabteil?';
const h1 = () => page.locator('h1').innerText();
const waitResult = () => page.waitForFunction((x) => { const h = document.querySelector('h1'); const b = document.querySelector('[data-act="check"]'); return h && (h.textContent !== x || (b && !b.disabled && !document.querySelector('.spin'))); }, START, { timeout: 10000 });
await page.goto(BASE + '?demo&api=live'); await page.evaluate(() => localStorage.clear()); await page.goto(BASE + '?demo&api=live');
console.log('API_SIMULATED =', await page.evaluate(() => API_SIMULATED));
const presets = MODE === 'down' ? [['normal']] : [['normal', 'Passt', '22.5'], ['exact', 'Passt, aber knapp', '14.0'], ['below', 'Passt nicht, knapp', '13.6'], ['above', 'Passt, aber knapp', '14.5'], ['round', 'Passt nicht, knapp', '13.98']];
for (const [id, head, sum] of presets) {
  if (!(await page.locator('#demoPanel').isVisible())) await page.click('#demoHandle');
  await page.click('[data-preset="' + id + '"]');
  await page.locator('[data-act="check"]').first().click();
  await waitResult();
  const s = (await page.locator('tr.sum').allInnerTexts()).join('');
  const alert = (await page.locator('.alert').allInnerTexts()).join(' ');
  if (MODE === 'down') console.log((await h1()) === START && /Keine Verbindung/.test(alert) ? 'PASS' : 'FAIL', 'api down -> error state:', await h1(), '/', alert.slice(0, 90));
  else console.log((await h1()) === head && s.includes(sum + ' m³') ? 'PASS' : 'FAIL', id, '->', await h1(), '/', s.replace(/\s+/g, ' ').slice(0, 60));
}
const v = await page.evaluate(() => apiVolume(1.0, 3.0, 3.8));
console.log('raw API 1.0x3.0x3.8 =', JSON.stringify(v), '| proxied requests:', hits);
console.log(log.slice(0, 3).join('\n'));
await browser.close();
