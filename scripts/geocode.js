// Place each PennyCollector location: US by ZIP code, elsewhere by city name (GeoNames cities1000).
const fs = require('fs');
const cities = require('cities.json');
const zc = require('zipcodes');
const CC = require('./countries.json');
const L = JSON.parse(fs.readFileSync('build/all.json'));
const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/ß/g, 'ss')
  .replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
const strip = t => norm(t).replace(/\b(shi|city|ku|ward|machi|cho|town|prefecture|ken|county|national park|np|st)\b/g,
  m => m === 'st' ? 'saint' : '').replace(/\s+/g, ' ').trim();
const idx = {};
for (const c of cities) { const k = c.country + '|' + norm(c.name); (idx[k] = idx[k] || []).push(c); }
const out = {}, st = { zip: 0, city: 0, none: 0 };
for (const x of L) {
  const a = x.acf || {}, info = CC[a.country];
  if (!info) continue;
  const cc = info.iso;
  let la = null, lo = null, q = '';
  if (cc === 'US' && a.zip) { const z = zc.lookup(String(a.zip).slice(0, 5)); if (z) { la = z.latitude; lo = z.longitude; q = 'zip'; } }
  if (la == null) {
    const parts = String(a.city || '').split(/\s+-\s+|,|\/|\(|\)|;/).map(s => s.trim()).filter(Boolean);
    const cand = [];
    for (const p of parts) { cand.push(norm(p), strip(p)); const w = norm(p).split(' '); if (w.length > 1) cand.push(w[0], w.slice(0, 2).join(' ')); }
    if (cc === 'GB' || cc === 'IE') cand.reverse();
    for (const k of cand) {
      let h = idx[cc + '|' + k]; if (!h) continue;
      if (cc === 'US' && a.state) { const f = h.filter(c => c.admin1 === a.state); if (!f.length) continue; h = f; }
      la = +h[0].lat; lo = +h[0].lng; q = 'city'; break;
    }
  }
  st[la == null ? 'none' : q]++;
  out[x.id] = { la, lo, q };
}
fs.writeFileSync('build/geo.json', JSON.stringify(out));
console.log('geocode', st);
