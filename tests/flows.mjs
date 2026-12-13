// Browser checks for the prototype: drives every flow, asserts the results and saves screenshots.
// Usage: serve docs/app on a local port, then: BASE_URL=http://localhost:8000/ node tests/flows.mjs <screenshot folder>
// Needs: npm install playwright. Exit code 1 on any FAIL, so a CI step can gate on it.
import { chromium } from 'playwright';
import { mkdirSync, readFileSync } from 'node:fs';

const BASE = (process.env.BASE_URL || 'http://localhost:8000/') + (process.argv[3] || '');
const ORIGIN = new URL(BASE).origin;
const OUT = process.argv[2];
mkdirSync(OUT, { recursive: true });
const log = [];
const ok = (name, cond, detail) => { log.push((cond ? 'PASS ' : 'FAIL ') + name + (detail ? ' :: ' + detail : '')); };
const finish = (code) => {
  console.log(log.join('\n'));
  const fails = log.filter((l) => l.startsWith('FAIL')).length;
  console.log('SUMMARY: ' + (log.length - fails) + ' PASS, ' + fails + ' FAIL');
  process.exit(code || (fails ? 1 : 0));
};

// Dates relative to today, so the suite does not expire (stored as ISO, typed as TT.MM.JJJJ).
const day = (n) => { const d = new Date(); d.setDate(d.getDate() + n); return d; };
const iso = (n) => { const d = day(n); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
const de = (n) => iso(n).split('-').reverse().join('.');

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, locale: 'de-CH' });
// Full-page captures: the action bar is sticky in the app; lay it out in flow so the picture shows the whole screen in order.
await ctx.addInitScript(() => { document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = '.actions,.tabs,.appbar{position:static !important} *{animation:none !important}'; document.head.appendChild(s); }); });
const page = await ctx.newPage();
const errors = [];
const foreign = [];
let fontRequests = 0;
page.on('pageerror', (e) => errors.push(String(e)));
page.on('request', (r) => { const u = r.url(); if (/^https?:/.test(u) && new URL(u).origin !== ORIGIN) foreign.push(u); if (/\/fonts\/barlow/.test(u)) fontRequests++; });
process.on('uncaughtException', (e) => { log.push('FAIL ABORTED: ' + String(e).split('\n')[0]); log.push('page errors: ' + errors.join(' ; ')); finish(1); });
const shot = (n) => page.screenshot({ path: OUT + '/' + n + '.png', fullPage: true });
const START = 'Passt dein Hausrat ins Lagerabteil?';
const h1 = () => page.locator('h1').innerText();
const waitH1 = (t) => page.waitForFunction((x) => document.querySelector('h1') && document.querySelector('h1').textContent === x, t, { timeout: 8000 });
const waitResult = () => page.waitForFunction((x) => { const h = document.querySelector('h1'); const b = document.querySelector('[data-act="check"]'); return h && (h.textContent !== x || (b && !b.disabled && !document.querySelector('.spin'))); }, START, { timeout: 8000 });
const act = (a, extra = '') => page.locator('[data-act="' + a + '"]' + extra).first().click();
const txt = (sel) => page.locator(sel).allInnerTexts();
const fresh = async (q = '') => { await page.goto(BASE + q); await page.evaluate(() => { localStorage.clear(); sessionStorage.clear(); }); await page.goto(BASE + q); };
// Typed path: catalogue size by id, or own dimensions [l, b, h].
const enter = async (boxes, need) => {
  await fresh();
  if (need) await page.fill('#need', need);
  for (let i = 0; i < boxes.length; i++) {
    if (i > 0) await act('add');
    const b = boxes[i];
    if (typeof b === 'string') await act('size', '[data-i="' + i + '"][data-id="' + b + '"]');
    else { await act('own', '[data-i="' + i + '"]'); for (const [k, v] of [['l', b[0]], ['b', b[1]], ['h', b[2]]]) await page.fill('[data-i="' + i + '"][data-k="' + k + '"]', v); }
  }
};

await fresh();
await shot('01-start');
ok('CW01 start: no catalogue suggestion before a first result', (await txt('#reco')).join('').trim() === '', (await txt('#reco')).join(''));
ok('CW02 size figure is labelled with its height', (await page.locator('.chip svg text').first().textContent()) === '1.62 m');
ok('CW09 tab reads "Konto"', (await txt('#acct')).join('') === 'Konto');
ok('price: catalogue shows a monthly price per size', /62 €/.test((await txt('[data-id="S"]')).join('')) && /191 €/.test((await txt('[data-id="XL"]')).join('')), (await txt('[data-id="S"]')).join(' '));
ok('realism: no "Beispiel" or "Demo" markers on start', !/Beispiel|Demo/.test((await txt('main')).join(' ')));
ok('F2 fonts come from the app folder', fontRequests > 0, 'font requests ' + fontRequests);

await act('size', '[data-i="0"][data-id="L"]');
await act('check');
await waitH1('Passt nicht');
const sub3 = (await txt('.hero .say')).join(' ') + ' / ' + (await txt('.gap')).join(' ');
ok('one L box: not enough + cartons (sentence in cartons, gap figure in m³)', (await txt('.hero .say')).join('') === 'Nein. Es fehlen etwa 50 Umzugskartons.' && (await txt('.gap .fig')).join('').replace(/\s/g, '') === '4.0m³' && (await txt('.gap')).join(' ').includes('fehlen'), sub3);
const acts3 = await txt('[data-act="fix"]');
// Fix order from direction B: the smallest sufficient fix first, the option with reserve second and labelled so; each with its price difference.
ok('C4 fixes on the page: smallest sufficient first, labelled reserve option second, both with price difference', /Grösse S dazunehmen/.test(acts3[0]) && /keine Reserve/.test(acts3[0]) && /\+62 € pro Monat/.test(acts3[0]) && /Mit Reserve/.test(acts3[1]) && /Grösse XL/.test(acts3[1]) && /4\.0 m³ Reserve/.test(acts3[1]) && /\+74 € pro Monat/.test(acts3[1]), acts3.join(' | '));
ok('C3 clear miss keeps the red cross banner', await page.evaluate(() => document.querySelector('.hero').className === 'hero no'));
ok('result shows the monthly rent', (await txt('tr.rent')).join('').includes('117 €'), (await txt('tr.rent')).join(''));
ok('result bar has one button', (await txt('.actions button')).length === 1, (await txt('.actions button')).join(' | '));
ok('F12 every action bar sits inside main', await page.evaluate(() => document.querySelectorAll('.actions').length === document.querySelectorAll('main .actions').length));
ok('U1 first check shows no re-check line', (await txt('.hero .recheck')).length === 0, (await txt('.hero .recheck')).join(''));
ok('F12 result announced in a live region', (await page.locator('#live').textContent()).startsWith('Passt nicht.'), await page.locator('#live').textContent());
ok('F12 focus on the step heading', await page.evaluate(() => document.activeElement && document.activeElement.tagName === 'H1'));
await shot('03-passt-nicht');

await act('fix', '[data-j="0"]');
await waitH1('Passt, aber knapp');
ok('U1 after an accepted suggestion the verdict says why it was checked again', (await txt('.hero .recheck')).join('') === 'Neu geprüft, weil wir mit dem genauen Wert rechnen.', (await txt('.hero .recheck')).join(''));
const note4 = (await txt('.note')).join(' ');
ok('CW04 knapp note: estimate, what to check, no re-measuring', note4.includes('Schätzung') && note4.includes('Prüf deine Liste') && !/[Nn]ach(zu)?mess|Miss /.test(note4), note4);
ok('CW05 primary action reads "Reservieren" with the monthly rent', (await txt('.actions .btn span')).join('') === 'Reservieren' && (await txt('.actions .btn small')).join('') === '· 179 € pro Monat', (await txt('.actions .btn')).join(''));
ok('C5 knapp note has at most 2 sentences', (note4.match(/[.?!](?=\s|$)/g) || []).length <= 2, note4);
ok('C5 exact sum vs need right under the sentence', (await txt('.hero .cmp')).join('') === '14.0 von 14.0 m³', (await txt('.hero .cmp')).join(''));
await shot('04-passt-knapp');

await act('toReserve');
await waitH1('Reservierung abschliessen');
ok('CW07 date fields show the format', (await txt('label[for="f-date"]')).join('').includes('TT.MM.JJJJ') && await page.getAttribute('[data-f="date"]', 'placeholder') === 'TT.MM.JJJJ');
ok('price: form shows the monthly rent', (await txt('main')).join(' ').includes('179 € pro Monat'), (await txt('main .card')).slice(0, 1).join(''));
await act('reserve');
ok('form: three errors on empty submit', (await txt('.err')).filter(Boolean).length === 3);
ok('form: summary names the three fields', (await txt('#formSum')).join('') === 'Bitte prüfen: Einlagern ab, Name, E-Mail', (await txt('#formSum')).join(''));
await page.fill('[data-f="date"]', de(30));
ok('CW06 summary and field error clear as the date becomes valid', (await txt('#formSum')).join('') === 'Bitte prüfen: Name, E-Mail' && (await txt('#ferr-date')).join('') === '' && !(await page.getAttribute('[data-f="date"]', 'class') || '').includes('bad'), (await txt('#formSum')).join(''));
await page.fill('[data-f="name"]', 'Julia Muster');
await page.fill('[data-f="mail"]', 'julia@beispiel.ch');
ok('CW06 summary gone once every field is valid', (await page.locator('#formSum').textContent()) === '' && (await txt('.err')).filter(Boolean).length === 0);
await page.fill('[data-f="until"]', '31.02.2030');
ok('CW07 impossible date named with the format', (await txt('#ferr-until')).join('').includes('TT.MM.JJJJ'), (await txt('#ferr-until')).join(''));
await page.fill('[data-f="until"]', '');
await shot('05-reservieren');
await act('reserve');
await waitH1('Reserviert');
const m6 = (await txt('main')).join(' ');
ok('booking: number and rent shown, no prototype markers', /LR-\d{6}/.test(m6) && m6.includes('179 €') && !/Beispiel|im Prototyp/.test(m6), m6.slice(0, 200));
ok('CW08 new calculation is labelled, cancel is a danger action', (await txt('[data-act="reset"]')).join(' ').includes('Neue Berechnung') && (await txt('[data-act="reset"]')).join(' ').includes('Reservierung bleibt') && (await page.getAttribute('[data-act="cancelAsk"]', 'class')) === 'danger');
ok('C6 confirmation: one timing statement, handover address, hours, phone', !m6.includes('7 Tage') && m6.includes('kostenlos stornieren') && m6.includes('Rheinlagerweg 7, 4057 Basel') && m6.includes('Mo–Fr 7.00–19.00 Uhr') && m6.includes('+41 61 555 47 20'), m6.slice(0, 400));
await shot('06-reserviert');
await page.goBack();
await page.waitForTimeout(300);
ok('R5 back after the confirmation shows the reservation, not a second form', await h1() === 'Reserviert' && (await page.locator('[data-f]').count()) === 0 && (await page.locator('[data-act="reserve"]').count()) === 0, await h1());

await page.goto(BASE);
const start2 = (await txt('main')).join(' ');
ok('reload: reservation + inputs still there', start2.includes('Deine Reservierung') && start2.includes('letzte Eingabe'));
await shot('07-start-mit-reservierung');

await act('openBooking');
await waitH1('Reserviert');
await act('editForm');
await waitH1('Reservierung ändern');
await page.fill('[data-f="date"]', de(45));
await act('reserve');
await waitH1('Reserviert');
const m8 = (await txt('main')).join(' ');
ok('edit date: saved + flash', m8.includes('Reservierung geändert') && m8.includes(de(45)), m8.slice(0, 160));

await act('editBoxes');
await waitH1(START);
ok('edit boxes: banner', (await txt('main')).join(' ').includes('Du änderst die Abteile'));
await act('remove', '[data-i="1"]');
await act('size', '[data-i="0"][data-id="XL"]');
await act('check');
await waitH1('Passt');
ok('edit boxes: primary label', (await txt('.actions button'))[0].includes('Änderung übernehmen'));
await act('toReserve');
await waitH1('Reserviert');
const b = await page.evaluate(() => JSON.parse(localStorage.getItem('lagerraum-box-check-reservierung-v1')));
ok('edit boxes: booking updated, same number', b.boxes.length === 1 && b.boxes[0].mode === 'XL' && b.form.date === iso(45), JSON.stringify(b.boxes));

await act('cancelAsk');
await shot('08-stornieren-nachfrage');
await act('cancelNo');
ok('cancel: "Nein" keeps it', await page.evaluate(() => !!localStorage.getItem('lagerraum-box-check-reservierung-v1')));
await act('cancelAsk');
await act('cancelYes');
await waitH1(START);
ok('cancel: removed + undo offered', (await txt('main')).join(' ').includes('storniert') && (await page.locator('[data-act="undoCancel"]').count()) === 1 && await page.evaluate(() => !localStorage.getItem('lagerraum-box-check-reservierung-v1')));
ok('F4 after cancel no name or e-mail in local or session storage', await page.evaluate(() => { const all = [localStorage, sessionStorage].flatMap((st) => Object.keys(st).map((k) => st.getItem(k))).join(' '); return !all.includes('Julia Muster') && !all.includes('julia@beispiel.ch'); }));
await shot('09-storniert');
await act('undoCancel');
await waitH1('Reserviert');
ok('undo: restored with name (same session)', (await txt('main')).join(' ').includes('wiederhergestellt') && (await txt('.hero p')).join('').includes('Julia Muster') && await page.evaluate(() => !!localStorage.getItem('lagerraum-box-check-reservierung-v1')));
await act('cancelAsk'); await act('cancelYes');
await waitH1(START);
await page.goto(BASE);
await act('undoCancel');
await waitH1('Reservierung ändern');
ok('F4 undo after reload asks for name and e-mail again', (await page.inputValue('[data-f="name"]')) === '' && (await txt('main')).join(' ').includes('Bitte Name und E-Mail ergänzen'));
await page.fill('[data-f="name"]', 'Julia Muster');
await page.fill('[data-f="mail"]', 'julia@beispiel.ch');
await act('reserve');
await waitH1('Reserviert');
ok('undo after reload: completed booking', (await txt('.hero p')).join('').includes('Julia Muster'));
await act('cancelAsk'); await act('cancelYes');
await waitH1(START);

// invalid input and CW03 own dimensions
await fresh();
await act('own', '[data-i="0"]');
ok('CW03 own dimensions: fields shown at once, no size cards to scroll past', (await page.locator('[data-k="l"]').count()) === 1 && (await page.locator('.chips').count()) === 0);
await page.fill('[data-i="0"][data-k="l"]', '3.0');
await page.fill('[data-i="0"][data-k="b"]', '-2');
await page.fill('[data-i="0"][data-k="h"]', '2.4');
await act('check');
ok('invalid: message names the field', (await txt('#err0')).join('') === 'Breite: Muss grösser als 0 sein', (await txt('#err0')).join(''));
await shot('10-ungueltige-eingabe');
await page.fill('[data-i="0"][data-k="b"]', '2.5');
ok('CW06 box error clears as the field becomes valid', (await txt('#err0')).join('') === '', (await txt('#err0')).join(''));
await fresh();
await act('size', '[data-i="0"][data-id="L"]');
await act('add');
await act('own', '[data-i="1"]');
await page.fill('[data-i="1"][data-k="l"]', '1.8');
await page.fill('[data-i="1"][data-k="b"]', '1.0');
ok('CW03 no sum while a value is missing', !(await txt('#pickSum')).join('').includes('m³'), (await txt('#pickSum')).join(''));
await page.fill('[data-i="1"][data-k="h"]', '2.0');
ok('CW03 live sum with own dimensions', (await txt('#pickSum')).join('').includes('Gewählt: 13.6 m³'), (await txt('#pickSum')).join(''));

// implausible sizes
await fresh();
await act('own', '[data-i="0"]');
await page.fill('[data-i="0"][data-k="l"]', '42');
await page.fill('[data-i="0"][data-k="b"]', '22');
await page.fill('[data-i="0"][data-k="h"]', '22.5');
ok('implausible: hint while typing', (await txt('#warn0')).join('').includes('sehr gross'), (await txt('#warn0')).join(''));
await act('check');
await waitH1('Passt');
const odd = (await txt('.note')).join(' ');
ok('implausible: result note + primary is "Masse prüfen"', odd.includes('Ungewöhnliche Masse') && (await txt('.actions button'))[0].includes('Masse prüfen'), (await txt('.actions button')).join(' | '));
await shot('11-unplausible-masse');

// more space than needed
await act('back');
await act('modeCat', '[data-i="0"]');
await act('size', '[data-i="0"][data-id="XL"]');
await act('add');
await act('size', '[data-i="1"][data-id="XL"]');
await act('check');
await waitH1('Passt');
ok('oversize: note + smaller option', (await txt('.note')).join(' ').includes('Deutlich mehr Platz') && (await txt('.note')).join(' ').includes('Kleinere Auswahl prüfen'));
await act('recoFix');
await page.waitForFunction(() => document.querySelectorAll('tr').length === 4, null, { timeout: 8000 });
ok('U1 same line after the "Kleinere Auswahl" suggestion', (await txt('.hero .recheck')).length === 1, (await txt('.hero .recheck')).join(''));
ok('oversize: one tap switches to suggestion', (await txt('tr')).join(' ').includes('Abteil 1 · Grösse XL') && (await txt('tr.diff')).join('').includes('4.0'));
await act('back');
await act('size', '[data-i="0"][data-id="L"]');
ok('CW01 suggestion appears after a first result, neutrally labelled', (await txt('#reco')).join(' ').includes('Kleinste Auswahl mit Reserve') && (await txt('#reco')).join(' ').includes('Grösse XL'), (await txt('#reco')).join(' '));

// Exact edges of the knapp zone, typed through the fields (need 14.0, Abteil 1 = L 10.0).
const edges = [
  ['13.3 knapp (edge inclusive)', ['L', ['1.1', '1.0', '3.0']], 'Passt nicht, knapp', '13.3'],
  ['14.7 knapp (edge inclusive)', ['L', ['2.35', '1.0', '2.0']], 'Passt, aber knapp', '14.7'],
  ['13.29 not knapp', ['L', ['1.0', '1.0', '3.29']], 'Passt nicht', '13.29'],
  ['14.71 not knapp', ['L', ['1.57', '1.0', '3.0']], 'Passt', '14.71'],
  ['13.98 passt nicht, never 14.0', ['L', ['1.99', '1.0', '2.0']], 'Passt nicht, knapp', '13.98']
];
for (const [name, boxes, head, sum] of edges) {
  await enter(boxes);
  await act('check');
  await waitResult();
  const s = (await txt('tr.sum')).join('');
  ok('edge ' + name, await h1() === head && s.includes(sum + ' m³') && !s.includes('14.0 m³'), (await h1()) + ' / ' + s);
}
ok('F9 13.98: missing 0.02, not 0.0', (await txt('tr.diff')).join('').includes('0.02 m³'), (await txt('tr.diff')).join(''));
await enter(['L', ['1.57', '1.0', '3.0']]);
await act('check');
await waitH1('Passt');
ok('F9 14.71: reserve 0.71, not 0.7', (await txt('tr.diff')).join('').includes('0.71 m³'), (await txt('tr.diff')).join(''));
// F9b: volumes are exact to the cm³, so sums carry up to 6 decimals. Just outside the zone (13.2996, 14.7004) the shown sum and gap
// must not round onto the zone edge (13.3 / 14.7 / 0.7) next to "ausserhalb der Knappzone".
for (const [name, boxes, head, sum, gap] of [
  ['13.2996 just below the zone', ['L', ['1.46', '2.26', '1.0']], 'Passt nicht', '13.2996', '0.7004'],
  ['14.7004 just above the zone', ['L', 'S', ['1.03', '0.68', '1.0']], 'Passt', '14.7004', '0.7004']]) {
  await enter(boxes);
  await act('check');
  await waitResult();
  const cmp = (await txt('.hero .cmp')).join(''), fig = (await txt('.gap .fig')).join('').replace(/\s/g, ''), s = (await txt('tr.sum')).join(''), d = (await txt('tr.diff')).join('');
  ok('F9b edge ' + name + ': sum and gap shown exactly, never on the zone edge', await h1() === head && cmp === sum + ' von 14.0 m³' && fig === gap + 'm³' && s.includes(sum + ' m³') && d.includes(gap + ' m³') && (await txt('.gap')).join(' ').includes('ausserhalb der Knappzone') && (await txt('.youl')).join('') === 'Deine Abteile ' + sum, (await h1()) + ' / ' + cmp + ' / ' + fig + ' / ' + d);
}
// F9c: a fix row's candidate total uses the same exact display as the result (own 4.7004 + L = 14.7004, not "14.7").
await enter([['39.17', '0.12', '1.0']]);
await act('check');
await waitResult();
const fixRows = (await txt('[data-act=fix]')).join(' || ');
ok('F9c fix row total never shown on the zone edge', fixRows.includes('14.7004 m³') && !/14\.7 m³/.test(fixRows), fixRows);
// B1/B2: float noise. 1.03 + 8.0842 + 4.8858 is exactly 14.0 in decimals and 13.999999999999998 in floats; EPS = 0 flips this check.
await enter([['1.0', '1.03', '1.0'], ['1.66', '4.87', '1.0'], ['1.02', '4.79', '1.0']]);
const liveNoise = (await txt('#pickSum')).join('');
await act('check');
await waitResult();
const mNoise = (await txt('main')).join(' ');
ok('B1/B2 float noise at 14.0: verdict and every display agree', liveNoise.includes('Gewählt: 14.0 m³') && await h1() === 'Passt, aber knapp' && mNoise.includes('Genau auf der Grenze') && !mNoise.includes('knapp unter') && (await txt('tr.sum')).join('').includes('14.0 m³'), liveNoise + ' / ' + (await h1()) + ' / ' + (await txt('tr.sum')).join(''));

// F1: malformed API answers show the retryable error instead of freezing.
for (const [name, val] of [['string', '"13.98"'], ['null', 'null'], ['missing key', 'undefined'], ['NaN', 'NaN'], ['negative', '-5']]) {
  await fresh();
  await act('size', '[data-i="0"][data-id="L"]');
  await page.evaluate((v) => { window.apiVolume = () => Promise.resolve(v === 'undefined' ? {} : { volume: v === 'NaN' ? NaN : JSON.parse(v) }); }, val);
  await act('check');
  await page.waitForSelector('.actions .alert', { timeout: 8000 });
  ok('F1 malformed API answer (' + name + '): error + retry', (await txt('.actions .alert')).join('').includes('Keine Verbindung') && (await txt('[data-act="check"]')).join('') === 'Nochmal prüfen' && await page.locator('[data-act="check"]').isEnabled());
}

// F3: a renamed or manipulated stored box type does not blank the app and does not run script.
await page.evaluate(() => {
  localStorage.setItem('lagerraum-box-check-v1', JSON.stringify({ needStr: '14.0', boxes: [{ mode: 'Z9', l: '', b: '', h: '' }] }));
  const res = { need: 14, vols: [4], total: 4 };
  localStorage.setItem('lagerraum-box-check-reservierung-v1', JSON.stringify({ resNo: 'LR-1', form: { date: '2030-01-01', name: 'A', mail: 'a@b.ch' }, boxes: [{ mode: '<img src=x onerror="window.__x=1">', l: '1', b: '1', h: '4' }], res: res }));
});
const errs0 = errors.length;
await page.goto(BASE);
await page.click('#tab-booking');
ok('F3 unknown stored box type ignored, no script', errors.length === errs0 && await h1() !== '' && await page.evaluate(() => window.__x === undefined && document.querySelectorAll('img').length === 0), errors.slice(errs0).join(';'));

// Presenter drawer: each mandatory case loads with one tap, the real "Prüfen" gives the expected verdict.
await fresh('?demo');
ok('demo drawer: collapsed to a handle at phone width, shows v2', (await page.locator('#demoHandle').innerText()).includes('v2') && !(await page.locator('#demoPanel').isVisible()));
await page.click('#demoHandle');
await shot('15-vorfuehrung-offen');
const presets = [['normal', 'Passt', '22.5'], ['exact', 'Passt, aber knapp', '14.0'], ['below', 'Passt nicht, knapp', '13.6'], ['above', 'Passt, aber knapp', '14.5'], ['round', 'Passt nicht, knapp', '13.98']];
for (const [id, head, sum] of presets) {
  if (!(await page.locator('#demoPanel').isVisible())) await page.click('#demoHandle');
  await page.click('[data-preset="' + id + '"]');
  ok('preset ' + id + ': clean start, drawer folds away', await h1() === START && !(await page.locator('#demoPanel').isVisible()));
  await act('check');
  await waitResult();
  const s = (await txt('tr.sum')).join('');
  ok('preset ' + id + ' -> ' + head + ' (' + sum + ')', await h1() === head && s.includes(sum + ' m³') && !(id === 'round' && s.includes('14.0')), (await h1()) + ' / ' + s);
}
await page.click('#demoHandle');
await page.click('[data-preset="invalid"]');
await act('check');
ok('preset invalid -> stays on input, names the field', await h1() === START && (await txt('#err0')).join('') === 'Höhe: Muss grösser als 0 sein', (await txt('#err0')).join(''));
ok('C2/E4 bar names the real error and its field', (await txt('#pickSum span')).join('') === 'Abteil 1: Höhe muss grösser als 0 sein' && !(await txt('#pickSum')).join('').includes('fehlt noch'), (await txt('#pickSum')).join(''));
await page.locator('#need').focus();
await act('jump');
ok('C2 "Zum Feld" jumps to the bad field', await page.evaluate(() => document.activeElement && document.activeElement.dataset.k === 'h' && document.activeElement.dataset.i === '0'));
await page.click('#demoHandle');
await page.locator('#simApi').check();
await page.click('#demoHandle');
await page.click('[data-preset="normal"]');
ok('R2 a preset switches the toggles off', await page.evaluate(() => !SIM.apiErr && !document.getElementById('simApi').checked));
await page.click('#demoHandle');
await page.locator('#simApi').check();
ok('R1 drawer folds after a toggle', !(await page.locator('#demoPanel').isVisible()));
await act('check');
await page.waitForSelector('.actions .alert', { timeout: 8000 });
ok('preset API-Fehler -> retryable error, inputs kept', (await txt('.alert')).join('').includes('Keine Verbindung') && await page.evaluate(() => S.boxes[0].mode === 'XL'));
await shot('12-api-fehler');
await page.click('#demoHandle');
await page.click('[data-preset="exact"]');
await page.click('#demoHandle');
await page.locator('#simSlow').check();
await act('check');
await page.waitForTimeout(1200);
ok('slow API: loading state shown', (await txt('[data-act="check"]')).join('').includes('Wird geprüft') && (await page.locator('[data-act="check"] .spin').count()) === 1);
await waitH1('Passt, aber knapp');
await page.click('#demoHandle');
await page.locator('#simSlow').uncheck();
await page.click('#demoHandle');
await page.locator('#simBook').check();
await act('toReserve');
await waitH1('Reservierung abschliessen');
await page.fill('[data-f="date"]', de(10)); await page.fill('[data-f="name"]', 'Anna Test'); await page.fill('[data-f="mail"]', 'anna@beispiel.ch');
await act('reserve');
await page.waitForFunction(() => /Nochmal senden/.test(document.querySelector('[data-act="reserve"]').textContent), null, { timeout: 8000 });
ok('reservation fails: message, data kept', (await txt('.actions .alert')).join('').includes('nicht gesendet') && await page.inputValue('[data-f="name"]') === 'Anna Test');
await page.click('#demoHandle');
await page.click('#simReset');
ok('reset demo: clean start, toggles off', await h1() === START && await page.evaluate(() => !SIM.bookErr && !SIM.apiErr && !SIM.slow && !localStorage.getItem('lagerraum-box-check-reservierung-v1')));
await page.goto(BASE + '?test');
ok('?test still opens the drawer', await page.locator('#demoHandle').isVisible());

// demo account: optional sign-in, editable profile, prefilled reservation form
await fresh();
ok('need hint in cartons', (await txt('#needHint')).join('').includes('0.08 m³'), (await txt('#needHint')).join(''));
// Usability test R3: "15,5" turned into "15.5" after +/-. The stepper keeps the separator the person typed.
await page.fill('#need', '15,5');
await act('need+');
ok('U-Test R3 stepper keeps the decimal comma (15,5 + 0.5 = 16,0)', await page.inputValue('#need') === '16,0', await page.inputValue('#need'));
await act('need-'); await act('need-');
ok('U-Test R3 stepper keeps the decimal comma downwards (16,0 - 1.0 = 15,0)', await page.inputValue('#need') === '15,0', await page.inputValue('#need'));
await page.fill('#need', '15.5');
await act('need+');
ok('U-Test R3 a typed decimal point stays a point (15.5 + 0.5 = 16.0)', await page.inputValue('#need') === '16.0', await page.inputValue('#need'));
await page.click('#acct');
await waitH1('Konto');
ok('CW09 account screen says it is optional', (await txt('main')).join(' ').includes('freiwillig'));
const acc = (await txt('main')).join(' ');
ok('C7 sign-in: e-mail and password, no persona name, no "beispiel"', (await txt('[data-act="login"]')).join('') === 'Anmelden' && !/Julia|Brandt|beispiel/i.test(acc) && await page.getAttribute('#l-pass', 'type') === 'password' && (await page.inputValue('#l-mail')).includes('@'), acc.slice(0, 300));
await shot('16-konto-anmelden');
await act('login');
ok('C7 empty password is refused', await h1() === 'Konto' && (await txt('#lerr-pass')).join('') === 'Bitte Passwort eingeben', (await txt('#lerr-pass')).join(''));
await page.fill('#l-pass', 'irgendwas');
await act('login');
await waitH1('Mein Konto');
ok('login: header shows name', (await txt('#acct')).join('').includes('Julia'));
await page.fill('[data-p="mail"]', 'kaputt');
await act('saveProfile');
ok('profile: invalid mail rejected', (await txt('#perr-mail')).join('').includes('gültige'));
await page.fill('[data-p="mail"]', 'j.brandt@beispiel.ch');
await page.fill('[data-p="phone"]', '+49 7621 555 99 99');
await act('saveProfile');
ok('profile: saved + feedback', (await txt('.saved')).join('').includes('gespeichert') && await page.evaluate(() => JSON.parse(localStorage.getItem('lagerraum-box-check-konto-v1')).phone === '+49 7621 555 99 99'));
await act('closeAccount');
await waitH1(START);
await act('size', '[data-i="0"][data-id="XL"]');
await act('check');
await waitH1('Passt');
await act('toReserve');
await waitH1('Reservierung abschliessen');
ok('reserve form prefilled from account', await page.inputValue('[data-f="name"]') === 'Julia Brandt' && await page.inputValue('[data-f="mail"]') === 'j.brandt@beispiel.ch');
await page.fill('[data-f="date"]', de(20));
await act('reserve');
await waitH1('Reserviert');
const dl = page.waitForEvent('download');
await act('ics');
const file = await dl;
ok('calendar file offered', /^lagerraum-LR-\d{6}\.ics$/.test(file.suggestedFilename()), file.suggestedFilename());
const ics = readFileSync(await file.path(), 'utf8');
ok('C6 calendar entry carries the handover address', ics.includes('LOCATION:Lagerraum Basel Nord\\, Rheinlagerweg 7\\, 4057 Basel'), (ics.match(/LOCATION:.*/) || [''])[0]);
await page.click('#acct');
await waitH1('Mein Konto');
ok('account lists the reservation', (await txt('main')).join(' ').includes('ab ' + de(20)));
await act('logout');
ok('logout: header back to "Konto", booking kept', (await txt('#acct')).join('') === 'Konto' && await page.evaluate(() => !!localStorage.getItem('lagerraum-box-check-reservierung-v1')));

// F11: switching tabs keeps an in-progress check (a reservation exists here).
await page.click('#tab-check');
await waitH1(START);
await page.fill('#need', '9');
await act('size', '[data-i="0"][data-id="S"]');
await page.click('#tab-booking');
await waitH1('Reserviert');
await page.click('#tab-check');
await waitH1(START);
ok('F11 tab switch keeps the input in progress', await page.inputValue('#need') === '9' && await page.getAttribute('[data-id="S"]', 'aria-pressed') === 'true', await page.inputValue('#need'));
await page.goto(BASE);
ok('F11 opening the reservation did not overwrite the saved input', await page.inputValue('#need') === '9');

// regressions from the three reviews
await fresh();
ok('check disabled until a size is picked', await page.locator('[data-act="check"]').isDisabled() && (await txt('[data-act="check"]')).join('').includes('Zuerst unten eine Grösse'));
await act('size', '[data-i="0"][data-id="XL"]');
ok('running sum from catalogue', (await txt('#pickSum')).join('').includes('18.0 m³'));
await act('check');
await waitH1('Passt');
await act('back');
await act('size', '[data-i="0"][data-id="S"]');
await page.goBack();
await page.waitForTimeout(200);
ok('browser back after changing boxes: no stale result', await h1() === START, await h1());
await act('add');
await page.goForward();
await page.waitForTimeout(200);
ok('forward with different box count: no crash', errors.length === 0 && await h1() === START, errors.join(';'));
await act('remove', '[data-i="1"]');
await act('size', '[data-i="0"][data-id="L"]');
await act('check');
await waitH1('Passt nicht');
await page.evaluate(() => { SIM.apiErr = true; });
await act('fix', '[data-j="0"]');
await page.waitForSelector('.actions .alert');
ok('failed fix: stays on result, selection untouched', await h1() === 'Passt nicht' && await page.evaluate(() => S.boxes.length === 1 && S.boxes[0].mode === 'L') && (await txt('.actions .alert')).join('').includes('unverändert'));
await page.evaluate(() => { SIM.apiErr = false; });
await act('fix', '[data-j="1"]');
await waitH1('Passt');
await act('toReserve');
await page.fill('[data-f="date"]', de(400));
await page.fill('[data-f="until"]', de(370));
await page.fill('[data-f="name"]', 'Anna Test');
await page.fill('[data-f="mail"]', 'anna@beispiel.ch');
await act('reserve');
ok('end before start is blocked, summary names it', await h1() === 'Reservierung abschliessen' && (await txt('.actions .alert')).join('').includes('Einlagern bis'), (await txt('.actions .alert')).join(''));
await page.fill('[data-f="until"]', de(445));
await act('reserve');
await waitH1('Reserviert');
ok('confirmation shows period with days', (await txt('.hero p')).join('').includes('bis ' + de(445) + ' (45 Tage)'), (await txt('.hero p')).join(''));
await act('editForm');
await page.fill('[data-f="name"]', 'Zed Unsaved');
await page.goBack();
await page.waitForTimeout(200);
ok('back out of edit form shows the saved booking', (await txt('.hero p')).join('').includes('Anna Test'), (await txt('.hero p')).join(''));
await act('editBoxes');
await act('size', '[data-i="0"][data-id="S"]');
await page.goBack();
await page.waitForTimeout(200);
ok('back out of edit boxes shows the saved boxes', (await txt('tr')).join(' ').includes('Abteil 1 · Grösse XL'), (await txt('tr')).join(' | '));
await act('cancelAsk');
ok('focus moves to the safe answer', await page.evaluate(() => document.activeElement && document.activeElement.dataset.act === 'cancelNo'));
await act('cancelYes');
await page.goto(BASE);
ok('undo survives a reload', (await page.locator('[data-act="undoCancel"]').count()) === 1);
await page.evaluate(() => { localStorage.setItem('lagerraum-box-check-reservierung-v1', '{"resNo":"LR-1"}'); localStorage.setItem('lagerraum-box-check-konto-v1', '{"name":null}'); });
await page.goto(BASE);
ok('malformed stored entries are ignored', errors.length === 0 && await h1() === START, errors.join(';'));
await fresh();
await act('own', '[data-i="0"]');
await page.fill('[data-i="0"][data-k="h"]', '250');
ok('cm typed as m: hint while typing', (await txt('#warn0')).join('').includes('in Metern'), (await txt('#warn0')).join(''));
await page.fill('[data-i="0"][data-k="l"]', '2.0');
await page.fill('[data-i="0"][data-k="b"]', '2.0');
await page.fill('[data-i="0"][data-k="h"]', '3.499');
await act('check');
ok('three decimals rejected', (await txt('#err0')).join('').includes('zwei Nachkommastellen'), (await txt('#err0')).join(''));
await page.fill('[data-i="0"][data-k="h"]', 'abc');
await page.fill('[data-i="0"][data-k="b"]', '');
ok('every bad field is named', /Breite.*Höhe/.test((await txt('#err0')).join('')), (await txt('#err0')).join(''));
await page.fill('#need', '1e2');
await act('check');
ok('1e2 is not a number here', (await txt('#needErr')).join('').includes('Bitte eine Zahl'), (await txt('#needErr')).join(''));
await page.evaluate(() => localStorage.clear());
await page.goto(BASE + '?n=14.0&b=2.0x2.0x2.5_2.0x1.1x2.0');
await waitH1('Passt, aber knapp');
ok('shared link 14.4: knapp, more-reserve option, bulky hint', (await txt('tr.diff')).join('').includes('0.4') && (await page.locator('[data-act="fix"]').count()) >= 1 && (await txt('.note')).join('').includes('Sperriges'));
await page.setViewportSize({ width: 320, height: 700 });
ok('no horizontal scroll at 320', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
await page.setViewportSize({ width: 390, height: 844 });
ok('no horizontal scroll at 390', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
await page.setViewportSize({ width: 1280, height: 800 });
await fresh('?demo');
await page.screenshot({ path: OUT + '/14-vorfuehrung-desktop.png' });

await page.setViewportSize({ width: 390, height: 844 });
// B3/B4/R4: a slow check that finishes while the user is elsewhere neither freezes nor navigates; it waits for the return to "Prüfen".
const seedBooking = () => page.evaluate((d) => localStorage.setItem('lagerraum-box-check-reservierung-v1', JSON.stringify({ resNo: 'LR-123456', form: { date: d, until: '', name: '', mail: '', pay: 'invoice' }, needStr: '14.0', boxes: [{ mode: 'XL', l: '3.0', b: '2.5', h: '2.4' }], res: { need: 14, vols: [18], total: 18 } })), iso(30));
await fresh();
await seedBooking();
await page.goto(BASE);
await act('size', '[data-i="0"][data-id="L"]');
await page.evaluate(() => { SIM.fixed = 1500; });
await act('check');
await page.click('#tab-booking');
await waitH1('Reserviert');
await page.waitForTimeout(1900);
ok('B3 result arriving on the reservation tab does not navigate', await h1() === 'Reserviert', await h1());
await page.goBack();
await page.waitForTimeout(300);
ok('B3 browser back after it: result shown, nothing frozen', await h1() === 'Passt nicht' && (await page.locator('.spin').count()) === 0 && (await page.locator('[data-act="fix"]:not([disabled])').count()) > 0, await h1());
await fresh();
await act('size', '[data-i="0"][data-id="L"]');
await page.evaluate(() => { SIM.fixed = 1500; });
await act('check');
await page.click('#acct');
await waitH1('Konto');
await page.waitForTimeout(1900);
ok('B4 result arriving on Konto does not pull the user away', await h1() === 'Konto', await h1());
await page.click('#tab-check');
ok('B4 returning to Prüfen shows the stored result', await h1() === 'Passt nicht', await h1());
await fresh();
await act('size', '[data-i="0"][data-id="L"]');
await act('check');
await waitH1('Passt nicht');
await act('fix', '[data-j="1"]');
await page.click('#tab-booking');
await waitH1('Reservierung');
await page.waitForTimeout(1900);
ok('R4 re-check result arriving on the Reservierung tab does not navigate', await h1() === 'Reservierung', await h1());
await page.click('#tab-check');
ok('R4 returning to Prüfen shows the new result', await h1() === 'Passt', await h1());
await page.evaluate(() => { SIM.fixed = null; });

// B5a: a v1 undo entry (with name and e-mail) is reduced on load. B5b: cancelling keeps the parked check.
await fresh();
await page.evaluate((d) => localStorage.setItem('lagerraum-box-check-storniert-v1', JSON.stringify({ resNo: 'LR-654321', form: { date: d, until: '', name: 'Vera Alt', mail: 'vera@alt.ch', pay: 'invoice' }, needStr: '14.0', boxes: [{ mode: 'XL', l: '3.0', b: '2.5', h: '2.4' }], res: { need: 14, vols: [18], total: 18 } })), iso(30));
await page.goto(BASE);
ok('B5a v1 undo entry loses name and e-mail on load, undo still offered', await page.evaluate(() => { const s = localStorage.getItem('lagerraum-box-check-storniert-v1') || ''; return s.includes('LR-654321') && !s.includes('Vera') && !s.includes('vera@alt.ch'); }) && (await page.locator('[data-act="undoCancel"]').count()) === 1);
await fresh();
await seedBooking();
await page.goto(BASE);
await page.fill('#need', '17.5');
await act('size', '[data-i="0"][data-id="XL"]');
await page.click('#tab-booking');
await waitH1('Reserviert');
await act('cancelAsk');
await act('cancelYes');
await waitH1(START);
ok('B5b cancelling the reservation keeps the parked check', await page.inputValue('#need') === '17.5' && await page.getAttribute('[data-id="XL"]', 'aria-pressed') === 'true' && await page.evaluate(() => JSON.parse(localStorage.getItem('lagerraum-box-check-v1')).needStr === '17.5'), await page.inputValue('#need'));

// R6: reload on the result or the form restores it; typed form fields survive in the session, never in localStorage.
await fresh();
await act('size', '[data-i="0"][data-id="XL"]');
await act('check');
await waitH1('Passt');
await page.reload();
await waitH1('Passt');
ok('R6 reload on the result recomputes and shows it', (await txt('tr.diff')).join('').includes('4.0'), (await txt('tr.diff')).join(''));
await act('toReserve');
await waitH1('Reservierung abschliessen');
await page.fill('[data-f="date"]', de(12));
await page.fill('[data-f="name"]', 'Rita Reload');
await page.fill('[data-f="mail"]', 'rita@reload.ch');
await page.reload();
await waitH1('Reservierung abschliessen');
ok('R6 reload on the form keeps the typed fields', await page.inputValue('[data-f="name"]') === 'Rita Reload' && await page.inputValue('[data-f="mail"]') === 'rita@reload.ch' && await page.inputValue('[data-f="date"]') === de(12));
ok('R6 no name or e-mail in localStorage', await page.evaluate(() => { const all = Object.keys(localStorage).map((k) => localStorage.getItem(k)).join(' '); return !all.includes('Rita') && !all.includes('rita@reload.ch'); }));

// F4b: reserve, switch tabs (the check in progress is parked), cancel, reload: no name or e-mail in any Web Storage.
await fresh();
await act('size', '[data-i="0"][data-id="XL"]');
await act('check');
await waitH1('Passt');
await act('toReserve');
await waitH1('Reservierung abschliessen');
await page.fill('[data-f="date"]', de(15)); await page.fill('[data-f="name"]', 'Paula Park'); await page.fill('[data-f="mail"]', 'paula@park.ch');
await act('reserve');
await waitH1('Reserviert');
await page.click('#tab-check');
await waitH1(START);
await page.click('#tab-booking');
await waitH1('Reserviert');
await act('cancelAsk'); await act('cancelYes');
await waitH1(START);
await page.reload();
await waitH1(START);
ok('F4b cancel after a tab switch, then reload: no name or e-mail in local or session storage', await page.evaluate(() => { const all = [localStorage, sessionStorage].flatMap((st) => Object.keys(st).map((k) => st.getItem(k))).join(' '); return !all.includes('Paula') && !all.includes('paula@park.ch'); }));

// C3/C4: knapp below has its own banner, offers the need edit, never puts a no-reserve fix first.
await fresh('?demo');
await page.click('#demoHandle');
await page.click('[data-preset="below"]');
await act('check');
await waitH1('Passt nicht, knapp');
ok('C3 knapp below: own state (half square, red like every "passt nicht"), sentence in cartons, gap in m³', await page.evaluate(() => document.querySelector('.hero').className === 'hero near' && !!document.querySelector('.hero .pill .sqm.half') && getComputedStyle(document.querySelector('.hero .pill')).color === getComputedStyle(document.querySelector('.gap .fig')).color) && (await txt('.hero .say')).join('') === 'Fast. Es fehlen etwa 5 Umzugskartons.' && (await txt('.gap .fig')).join('').replace(/\s/g, '') === '0.4m³', (await txt('.hero .say')).join(' '));
const fixB = await txt('[data-act="fix"]');
ok('C4 knapp below: smallest sufficient fix first with its price difference, reserve option labelled, need edit offered', fixB.length === 2 && /Abteil 2 durch Grösse S ersetzen/.test(fixB[0]) && /\+4 € pro Monat/.test(fixB[0]) && /Mit Reserve/.test(fixB[1]) && !/keine Reserve|\(knapp\)/.test(fixB[1]) && (await page.locator('[data-act="editNeed"]').count()) === 1, fixB.join(' | '));
ok('C5 knapp-below note at most 2 sentences', ((await txt('.note')).join(' ').match(/[.?!](?=\s|$)/g) || []).length <= 2, (await txt('.note')).join(' '));
await shot('17-knapp-darunter');
await act('editNeed');
ok('C4 "Bedarf anpassen" opens the need field', await h1() === START && await page.evaluate(() => document.activeElement && document.activeElement.id === 'need'));

// Lagerabteil wording (jth 25.11.2026 read "Box" as moving boxes): no visible "Box"/"Boxen" in text, aria or titles on
// start, knapp-below result, form, confirmation and Konto; the sizes compare to everyday rooms; cartons that do not fit stand outside.
const boxWords = () => page.evaluate(() => { const t = [document.title, document.body.innerText, ...[...document.querySelectorAll('#live,#calc,#toast')].map((e) => e.textContent), ...[...document.querySelectorAll('[aria-label],[title]')].map((e) => (e.getAttribute('aria-label') || '') + ' ' + (e.getAttribute('title') || ''))].join(' '); return t.match(/\bBox(en)?\b/g) || []; });
const seenBox = [];
await fresh('?demo');
seenBox.push(...await boxWords());
ok('W1 start: rented unit named "Lagerabteil", add button and size cards read as storage units', await h1() === 'Passt dein Hausrat ins Lagerabteil?' && (await txt('#qbox')).join('').startsWith('Welches Abteil?') && (await txt('#qbox small')).join('') === 'Bis zu 4 Abteile lassen sich kombinieren.' && (await txt('[data-act="add"]')).join('').startsWith('Zweites Abteil dazunehmen') && (await page.locator('[data-id="S"] em').innerText()) === '≈ begehbarer Schrank' && (await page.locator('[data-id="XL"] em').innerText()) === '≈ halbe Garage', (await txt('[data-act="add"]')).join(''));
await page.click('#demoHandle');
await page.click('[data-preset="below"]');
await act('check');
await waitH1('Passt nicht, knapp');
seenBox.push(...await boxWords());
ok('W2 carton grid: two open units with a raised door, "5 draussen" outside, labels name the Abteil', (await page.locator('.cartons .cbox:not(.out) .unit').count()) === 2 && (await txt('.cbox.out .cl')).join('') === '5 draussen' && (await txt('.cbox:not(.out) .cl'))[0] === 'Abteil 1 · L' && (await page.locator('.gauge').getAttribute('aria-label')).startsWith('Deine Abteile 13.6'), (await txt('.cbox .cl')).join(' | '));
await act('fix', '[data-j="0"]');
await waitH1('Passt, aber knapp');
await act('toReserve');
await waitH1('Reservierung abschliessen');
seenBox.push(...await boxWords());
await page.fill('[data-f="date"]', de(15)); await page.fill('[data-f="name"]', 'Wanda Wort'); await page.fill('[data-f="mail"]', 'wanda@wort.ch');
await act('reserve');
await waitH1('Reserviert');
seenBox.push(...await boxWords());
ok('W3 confirmation: "Deine Abteile sind ab … bereit", ticket lists "Abteile", edit button "Abteile ändern"', /^Deine Abteile sind ab \S+, \d\d\.\d\d\. bereit\.$/.test((await txt('.hero .say')).join('')) && (await txt('.ticket dt'))[0] === 'Abteile' && (await txt('[data-act="editBoxes"]')).join('') === 'Abteile ändern', (await txt('.hero .say')).join(''));
await page.click('#acct');
seenBox.push(...await boxWords());
ok('W4 no visible "Box"/"Boxen" in text, aria-labels or titles (start, knapp-below result, form, confirmation, Konto)', seenBox.length === 0, seenBox.join(', '));
await act('closeAccount');
await page.click('#tab-booking');
await waitH1('Reserviert');
await act('cancelAsk'); await act('cancelYes');
await waitH1(START);

// Layout at real phone viewports, without the full-page capture style: start card, form chrome, focused field, drawer.
const ctx2 = await browser.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, locale: 'de-CH' });
const p2 = await ctx2.newPage();
p2.on('pageerror', (e) => errors.push(String(e)));
for (const [w, hgt] of [[390, 664], [375, 553]]) {
  const tag = w + 'x' + hgt;
  await p2.setViewportSize({ width: w, height: hgt });
  await p2.goto(BASE); await p2.evaluate(() => { localStorage.clear(); sessionStorage.clear(); }); await p2.goto(BASE);
  const st = await p2.evaluate(() => { const c = document.querySelector('.chip').getBoundingClientRect(), a = document.querySelector('.actions').getBoundingClientRect(); return { cb: c.bottom, at: a.top }; });
  const cue = (await p2.locator('[data-act="check"]').innerText()).includes('unten');
  if (w === 390) ok('C1 start ' + tag + ': first size card whole above the action bar', st.cb <= st.at + 0.5, JSON.stringify(st));
  else ok('C1 start ' + tag + ': whole first card or a scroll cue in the bar', st.cb <= st.at + 0.5 || cue, JSON.stringify(st) + ' cue=' + cue);
  ok('C1 cards show cartons, need names its source', (await p2.locator('[data-id="S"]').innerText()).includes('≈ 50 Kartons') && (await p2.locator('label[for="need"]').innerText()).includes('Umzugsfirma'));
  await p2.screenshot({ path: OUT + '/v-' + tag + '-1-start.png' });
  await p2.locator('[data-act="size"][data-i="0"][data-id="XL"]').click();
  await p2.locator('[data-act="check"]').click();
  await p2.waitForFunction(() => document.querySelector('h1').textContent === 'Passt', null, { timeout: 8000 });
  await p2.locator('[data-act="toReserve"]').click();
  await p2.waitForFunction(() => document.querySelector('h1').textContent === 'Reservierung abschliessen', null, { timeout: 8000 });
  const chrome = await p2.evaluate(() => (document.querySelector('.actions').offsetHeight + document.querySelector('.tabs').offsetHeight) / innerHeight);
  ok('R3 form ' + tag + ': fixed bars take at most 25 %', chrome <= 0.25, (chrome * 100).toFixed(1) + ' %');
  await p2.screenshot({ path: OUT + '/v-' + tag + '-3-form.png' });
  await p2.locator('[data-f="mail"]').focus();
  await p2.waitForTimeout(250);
  const fv = await p2.evaluate(() => { const f = document.querySelector('[data-f="mail"]').getBoundingClientRect(), a = document.querySelector('.actions').getBoundingClientRect(); return { top: f.top, bottom: f.bottom, bar: a.top, tabs: getComputedStyle(document.querySelector('.tabs')).display }; });
  ok('R3 focused field ' + tag + ': in view above the bar, tab bar yields', fv.top >= 56 && fv.bottom <= fv.bar && fv.tabs === 'none', JSON.stringify(fv));
  await p2.fill('[data-f="date"]', de(14)); await p2.fill('[data-f="name"]', 'Mia Probe'); await p2.fill('[data-f="mail"]', 'mia@probe.ch');
  await p2.locator('[data-act="reserve"]').click();
  await p2.waitForFunction(() => document.querySelector('h1').textContent === 'Reserviert', null, { timeout: 8000 });
  await p2.screenshot({ path: OUT + '/v-' + tag + '-4-confirm.png' });
}
await p2.setViewportSize({ width: 390, height: 664 });
await p2.goto(BASE + '?demo'); await p2.evaluate(() => { localStorage.clear(); sessionStorage.clear(); }); await p2.goto(BASE + '?demo');
await p2.click('#demoHandle');
await p2.click('[data-preset="normal"]');
await p2.locator('[data-act="check"]').click();
await p2.waitForFunction(() => document.querySelector('h1').textContent === 'Passt', null, { timeout: 8000 });
await p2.locator('[data-act="toReserve"]').click();
await p2.waitForFunction(() => document.querySelector('h1').textContent === 'Reservierung abschliessen', null, { timeout: 8000 });
await p2.click('#demoHandle');
await p2.locator('#simBook').check();
const hit = await p2.evaluate(() => { const b = document.querySelector('[data-act="reserve"]').getBoundingClientRect(); const e = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2); return !!(e && e.closest('[data-act="reserve"]')); });
ok('R1 phone drawer folds after a toggle, the reserve button is tappable', hit && !(await p2.locator('#demoPanel').isVisible()));
await p2.click('#demoHandle');
await p2.mouse.click(8, 140);
ok('R1 tap outside folds the drawer', !(await p2.locator('#demoPanel').isVisible()));
await ctx2.close();

ok('no request leaves the origin', foreign.length === 0, foreign.slice(0, 5).join(' '));
ok('no page errors', errors.length === 0, errors.join(' ; '));
await browser.close();
finish(0);
