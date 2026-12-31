/* Reads today's open lifts and pistes from the resorts' own public pages and writes status.json, keyed by the ids in geo.json.
   Run by .github/workflows/status.yml. Serre Chevalier is left out: its live map asks automated readers to stay away.
   node tools/status.mjs <out.json> [debug] */
import fs from 'node:fs';
const ROOT = new URL('..', import.meta.url);
const get = async (u, json) => { const r = await fetch(u, { headers: { 'User-Agent': 'ski-map-status/1.0' }, signal: AbortSignal.timeout(40000) }); if (!r.ok) throw Error(`${u}: HTTP ${r.status}`); return json ? r.json() : r.text(); };
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', bull: '•', ndash: '–', mdash: '—', middot: '·', rsquo: '’', szlig: 'ß', ccedil: 'ç' }, ACC = { grave: '\u0300', acute: '\u0301', circ: '\u0302', tilde: '\u0303', uml: '\u0308' };
const text = h => h.replace(/<!--[\s\S]*?-->|<[^>]*>/g, ' ').replace(/&(?:#x([0-9a-f]+)|#(\d+)|([a-z])(grave|acute|circ|tilde|uml)|(\w+));/gi, (m, x, d, l, a, n) => x ? String.fromCodePoint(parseInt(x, 16)) : d ? String.fromCodePoint(+d) : a ? (l + ACC[a.toLowerCase()]).normalize('NFC') : ENT[n] ?? m).replace(/\s+/g, ' ').trim();
const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Zurich' }).format(new Date());
const all = (s, re) => [...s.matchAll(re)];

/* each reader gives [{t:'l'|'p', n:name, s:0|1|2, h?:hours}] and stops with an error if the page is not from today */
const R = {
  async zermatt() {
    const out = [], now = today().slice(2);
    for (const tab of [3000412, 3000413, 3000414, 3000415, 3000416]) {
      const { html } = await get(`https://www.matterhornparadise.ch/en/facility-tab?tab=${tab}&date=`, true);
      if (!html.includes(`<time datetime="${now}">`)) throw Error('not from today');
      const st = t => /^open/i.test(t) ? 1 : /prep/i.test(t) ? 2 : 0;
      for (const it of html.split('facilities-collapse-item__header d-none').slice(1)) {
        const n = it.match(/collapse-item__name">([\s\S]*?)<\/span>/), q = it.match(/collapse-item__text">\s*([^<]*?)\s*</), h = it.match(/<span>(\d{1,2}:\d\d\s*-\s*\d{1,2}:\d\d)<\/span>/)?.[1];
        if (n && q) out.push({ t: 'l', n: text(n[1]), s: st(q[1]), h });
      }
      for (const m of all(html, /facilities-pist-item[\s\S]*?text-nowrap">([^<]*)<\/span>\s*<span class="font-default-bold pe-2">([^<]*)<\/span>[\s\S]*?collapse-item__text[^>]*>\s*([^<]*?)\s*</g)) out.push({ t: 'p', n: text(m[1] + ' ' + m[2]), s: st(m[3]) });
    }
    return out;
  },
  async cervinia() {
    const s = await get('https://www.cervinia.it/en/impianti'), out = [];
    for (const part of s.split(/(?=<h5[^>]*>\s*(?:Ski lifts|Slopes)\s*<)/).slice(1)) {
      const t = /^<h5[^>]*>\s*Ski/.test(part) ? 'l' : 'p';
      for (const it of part.split(/<div class="_9mYiO|<span class="size-18 demi u-flex/).slice(1)) { const m = it.match(/^([\s\S]*?)<span class="[^"]*impianto-status-([A-Z])/); if (m) out.push({ t, n: text('<' + m[1]), s: { O: 1, P: 2 }[m[2]] ?? 0, h: t === 'l' ? it.match(/size-16">\s*(\d+:\d\d - \d+:\d\d)/)?.[1] : undefined }); }
    }
    return out;
  },
  async verbier() {
    const s = await get('https://verbier4vallees.ch/en/useful-information/live-information-winter'), d = s.match(/Last update (\d\d)\.(\d\d)\.(\d{4})/);
    if (!d || `${d[3]}-${d[2]}-${d[1]}` !== today()) throw Error('not from today');
    return s.split('facility-item stretch-link').slice(1).map(q => {
      const k = q.match(/circle-icon__icon icon icon-([a-z0-9-]+)/)?.[1] ?? '', n = q.match(/<h3 class="[^"]*facility-item__title[^"]*">([\s\S]*?)<\/h3>([\s\S]*?)facility-item__status-text">([^<]*)</); if (!n) return {};
      return { t: k === 'slope' ? 'p' : /gondola|cablecar|chairlift|teleski|carpet/.test(k) ? 'l' : '', n: text(n[1]), s: { open: 1, closed: 0, 'in preparation': 2 }[n[3].trim()], h: text(n[2]).match(/\d\d:\d\d - \d\d:\d\d/)?.[0] };
    }).filter(x => x.t && x.s != null);
  },
  async jungfrau() {
    const j = await get('https://www.jungfrau.ch/api/live-data/resort?locale=en', true), out = [];
    for (const r of j.resorts) {
      if (Date.now() - Date.parse(r.lastUpdated) > 864e5) continue;
      for (const l of r.lifts) if (!/BUS|AVALANCHE/.test(l.liftType)) out.push({ t: 'l', n: text(l.name), s: +(l.status === 'OPEN'), h: l.info?.match(/\d\d:\d\d - \d\d:\d\d/)?.[0] });
      for (const l of r.tracks) if (/^PISTE|SKI/.test(l.trackType)) out.push({ t: 'p', n: text(l.name), s: +(l.status === 'OPEN'), raw: l.trackType });
    }
    return out;
  },
  async engelberg() {
    const s = await get('https://www.engelberg.ch/en/open-trails/');
    return all(s, /facilities-item"><div class="parts"><div class="parts-cell"><i class="icon-status-([a-z-]+)"><\/i><\/div><div class="parts-cell"><!-- ([a-z0-9_-]+) -->[\s\S]*?<div class="parts-cell"><p>([\s\S]*?)<\/p>/g)
      .map(m => ({ t: /bahn|skilift|foerderband/.test(m[2]) ? 'l' : /^piste|talabfahrt|ski-special/.test(m[2]) ? 'p' : '', n: text(m[3]), s: +(m[1] === 'check'), raw: m[1] + ' ' + m[2] })).filter(x => x.t);
  },
  async andermatt() {
    const out = [];
    for (const [k, t] of [['anlagen', 'l'], ['pisten', 'p']]) for (const a of ['gemsstock', 'andermatt-oberalppass', 'oberalppass-dieni', 'sedrun', 'disentis']) {
      const s = await get(`https://live.andermatt-sedrun-disentis.ch/${k}/${a}`);
      for (const m of all(s, /anlage-card-detail status-(\d)">\s*<span class="anlage-card-detail-label">([\s\S]*?)<\/span>/g)) out.push({ t, n: text(m[2]), s: +(m[1] === '2') });
    }
    return out;
  },
  async frutt() {
    const s = await get('https://frutt.ch/anlagen-und-karte');
    const out = [];
    for (const [t, w] of [['l', 'Anlagen'], ['p', 'Pisten']]) {
      const part = s.split(new RegExp(`/>\\s*${w}\\s*<span>`))[1]?.split('uk-accordion-title')[0] ?? '';
      for (const m of all(part, /infosnow-status-icon" src="\/assets\/APG_custom\/(\d)\.svg" alt=""><span>([^<]*)<\/span><\/div>(?:<div class="infosnow-type-wrapper"><span class="infosnow-type-initial">([^<]*)<)?/g)) out.push({ t, n: text((m[3] && t === 'p' ? m[3] + ' ' : '') + m[2]), s: { 1: 1, 2: 2 }[m[1]] ?? 0 });
    }
    return out;
  },
  async formigal() {
    const s = await get('https://www.aramon.com/formigal-panticosa/partes/parteNieve');
    const out = [];
    for (const part of s.split('score-list__title">').slice(1)) {
      const t = /^Pistas/.test(part) ? 'p' : /^Remontes/.test(part) ? 'l' : '';
      if (t) for (const m of all(part, /score-item">\s*<div class="icon-slope"[^>]*aria-label="([^"]*)"[\s\S]*?score-item__text">([\s\S]*?)<\/span>\s*<div class="tag-legend tag-legend--([a-z]+)">/g)) out.push({ t, n: text(m[2]), k: t === 'l' ? m[1] : undefined, s: { open: 1, process: 2, warning: 2 }[m[3]] ?? 0 });
    }
    return out;
  }
};

/* which readers cover which part of the map; `only` = the reader is that part's own resort, so a bare piste number is enough */
const SRC = {
  zermatt: { a: 'zermatt', n: 'Zermatt', u: 'https://www.matterhornparadise.ch/en/plan-and-book/open-lifts-and-slopes' },
  cervinia: { a: 'zermatt', n: 'Cervinia', u: 'https://www.cervinia.it/en/impianti' },
  verbier: { a: 'verbier', n: 'Verbier 4 Vallées', u: 'https://verbier4vallees.ch/en/useful-information/live-information-winter' },
  engelberg: { a: 'engelberg', sec: ['Titlis & Jochpass', 'Brunni'], n: 'Engelberg', u: 'https://www.engelberg.ch/en/open-trails/' },
  andermatt: { a: 'engelberg', sec: ['Andermatt Gemsstock', 'Andermatt, Oberalp & Sedrun'], n: 'Andermatt–Sedrun–Disentis', u: 'https://live.andermatt-sedrun-disentis.ch/anlagen/gemsstock' },
  jungfrau: { a: 'engelberg', sec: ['Kleine Scheidegg & Männlichen', 'Grindelwald First & Bussalp'], n: 'Grindelwald–Wengen', u: 'https://www.jungfrau.ch/en-gb/live/' },
  frutt: { a: 'engelberg', sec: ['Melchsee-Frutt'], also: ['Meiringen-Hasliberg'], n: 'Melchsee-Frutt', u: 'https://frutt.ch/anlagen-und-karte' },
  formigal: { a: 'formigal', n: 'Formigal-Panticosa', u: 'https://www.aramon.com/formigal-panticosa/partes/parteNieve' }
};
const GEN = new Set('luftseilbahn sesselbahn sessellift gondelbahn pendelbahn skilift seilbahn telesqui funicular railways lift bahn 4er 6er piste skipiste rot blau schwarz gletscherbahn findelbahn funivia chairlift lower the and la le les el los las du de di del da des tmx tscd6 10 telemixt talabfahrt standard'.split(' '));
const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/ß/g, 'ss').replace(/œ/g, 'oe').replace(/['’]/g, ' ');
const parse = (n, t) => {
  let s = norm(n), no = ''; const m = s.match(/^(\d+)((?:\.\d+)?)\s?((?:bis|ter|[a-z])?)(?=\s|$)/); if (m) { no = m[1] + m[2] + m[3]; s = s.slice(m[0].length); }
  const w0 = s.split(/[^a-z0-9]+/).filter(Boolean), w = w0.filter(x => !GEN.has(x)); return { no: t === 'p' ? no : '', w: [...new Set(w.length ? w : w0)] };
};
const near = (a, b) => { if (a === b) return true; if (Math.min(a.length, b.length) < 5 || Math.abs(a.length - b.length) > 1) return false; let i = 0, j = 0, d = 0; while (i < a.length && j < b.length) { if (a[i] === b[j]) { i++; j++; } else { if (++d > 1) return false; if (a.length > b.length) i++; else if (b.length > a.length) j++; else { i++; j++; } } } return d + a.length - i + b.length - j <= 1; };
const score = (f, x, own) => {
  const c = f.w.filter(a => x.w.some(b => near(a, b))).length, u = f.w.length + x.w.length - c, j = u ? c / u : 0;
  if (f.no && x.no) return f.no === x.no ? (!f.w.length ? (own ? .8 : 0) : !x.w.length ? 0 : j >= .3 ? 1 + j : 0) : j === 1 && f.w.length > 0 ? .7 : 0;
  return j === 1 ? .95 : j >= .75 ? .7 : 0;
};
const geo = {}; for (const a of new Set(Object.values(SRC).map(x => x.a))) {
  const F = ['geo.json', 'geo-wide.json'].flatMap(f => { try { return JSON.parse(fs.readFileSync(new URL(`areas/${a}/${f}`, ROOT))).f; } catch { return []; } }).filter(f => (f.t === 'p' || f.t === 'l') && !f.name.startsWith('Unnamed')), P = F.filter(f => f.t === 'p' && f.path.length);
  for (const f of F) if (f.t === 'l' && f.path.length) { const q = f.path[0][0], d = p => (p.path[0][0][0] - q[0]) ** 2 + (p.path[0][0][1] - q[1]) ** 2; f.near = P.reduce((b, p) => d(p) < d(b) ? p : b).sec; }
  geo[a] = F.map(f => ({ id: f.id, t: f.t, g: f.g, name: f.name, sec: f.t === 'l' ? f.near : f.sec, ...parse(f.name, f.t) }));
}
const ALIAS = JSON.parse(fs.readFileSync(new URL('status-names.json', import.meta.url)));
function match(k, L) {
  const S = SRC[k], out = {}, dbg = []; for (const x of L) Object.assign(x, parse(x.n, x.t));
  for (const f of geo[S.a]) {
    const own = !S.sec || S.sec.includes(f.sec); if (!own && !S.also?.includes(f.sec)) continue;
    const al = ALIAS[k]?.[f.name + '|' + f.g] ?? ALIAS[k]?.[f.name]; let c = al === undefined ? [] : L.filter(x => x.t === f.t && [al].flat().includes(x.n)), b = 0;
    if (al === undefined) for (const x of L) if (x.t === f.t) { const s0 = score(f, x, own), s = s0 && s0 + (norm(f.name) === norm(x.n) ? .01 : 0); if (s > b + 1e-6) { b = s; c = [x]; } else if (s && Math.abs(s - b) < 1e-6) c.push(x); }
    /* a different number with the same words: only if the map has no piste of its own with that number */
    if (b < .75 && c.length && f.no && c.some(x => x.no && geo[S.a].some(g => g.t === 'p' && g.no === x.no && g.w.join() === f.w.join()))) c = [];
    if (f.no && !f.w.length && c.length > 1) c = []; // a bare number that several pistes share
    /* two rows that disagree: say nothing rather than guess */
    if (c.length && c.every(x => x.s === c[0].s)) out[f.id] = c[0].h && c.length === 1 ? [c[0].s, c[0].h.replace(/\s/g, '')] : [c[0].s];
    dbg.push([f.t, f.name, c.map(x => x.n + '=' + x.s)]);
  }
  if (process.argv[3]) { console.log(`== ${k}`); for (const d of dbg) console.log(d[2].length ? '  ' : '✗ ', ...d); console.log('  unused:', L.filter(x => !dbg.some(d => d[2].includes(x.n + '=' + x.s))).map(x => x.t + ' ' + x.n).join(' | ')); }
  return out;
}
const at = new Date().toISOString(), res = {};
let old = {}; try { old = JSON.parse(fs.readFileSync(process.argv[2])).src; } catch {}
await Promise.all(Object.entries(R).map(async ([k, f]) => {
  try {
    const go = async n => { try { return await f(); } catch (e) { if (!n) throw e; await new Promise(r => setTimeout(r, 6e4)); return go(n - 1); } }; // the next run is 2 hours away, so try three times
    const seen = new Set(), L = (await go(process.argv[3] ? 0 : 2)).filter(x => { const q = x.t + x.n; return x.n && (seen.has(q) ? false : seen.add(q)); }); if (L.length < 10) throw Error('hardly anything found on the page');
    const n = (t, o) => L.filter(x => x.t === t && (!o || x.s === 1)).length;
    res[k] = { a: SRC[k].a, sec: SRC[k].sec, n: SRC[k].n, u: SRC[k].u, at, l: [n('l', 1), n('l')], p: [n('p', 1), n('p')], f: match(k, L) };
  } catch (e) { console.error(`${k}: ${e.message}`); if (old[k]) res[k] = old[k]; /* keeps its own older time; the app shows only what was read today */ }
}));
if (!Object.values(res).some(x => x.at === at)) { console.error('no resort could be read'); process.exit(1); }
fs.writeFileSync(process.argv[2], JSON.stringify({ at, src: Object.fromEntries(Object.keys(SRC).filter(k => res[k]).map(k => [k, res[k]])) }));
