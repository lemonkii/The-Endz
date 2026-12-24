// What the game is running on, and how models are fetched. Phones and tablets get the lighter copies in assets/lite
// (made by tools/publish/lite.py). Add ?lite or ?full to the address to force one or the other.
import { FULL, SMALL } from './data/sizes.js';
const asked = new URLSearchParams(location.search);
export const TOUCH = matchMedia('(pointer: coarse)').matches;
export const LITE = asked.has('lite') || TOUCH && !asked.has('full');
// turned down step by step when a phone cannot keep up (main.js): how far small things are drawn, the mirror in the water, the picture's height
export const EASE = { step: 0, reach: LITE ? .75 : 1, mirror: true, scale: 1 };

const got = { now: 0, all: 0 }; let told = 0;
function tell(n) { got.now += n; const t = performance.now(), el = document.getElementById('loadmsg'); if (!el || t - told < 120 && got.now < got.all) return; told = t; el.textContent = got.now < got.all ? `Loading ${Math.floor(got.now / 1e6)} of ${Math.ceil(got.all / 1e6)} MB…` : 'Putting it all together…'; }
async function read(url) { // the whole file, counted as it comes in
  const r = await fetch(url); if (!r.ok) throw new Error(`${r.status} for ${url.split('/').pop()}`); if (!r.body?.getReader) { const b = new Uint8Array(await r.arrayBuffer()); tell(b.length); return b; }
  const rd = r.body.getReader(), L = []; let n = 0; try { for (;;) { const { done, value } = await rd.read(); if (done) break; L.push(value); n += value.length; tell(value.length); } } catch (e) { tell(-n); throw e; }
  const o = new Uint8Array(n); n = 0; for (const p of L) { o.set(p, n); n += p.length; } return o;
}
async function tries(url, k) { for (let i = 1; ; i++) try { return await read(url); } catch (e) { if (i >= k) throw e; await new Promise(r => setTimeout(r, 700 * i)); } } // a dropped connection gets another go
export async function model(url) {
  const name = url.split('/').pop().replace(/\.glb.*$/, ''), list = LITE && SMALL[name] ? SMALL : FULL; got.all += list[name] || 0; let b;
  if (list === SMALL) try { b = await tries(url.replace(/assets\/.*$/, `assets/lite/${name}.glb`), 3); } catch (e) { console.warn('no light copy of ' + name, e.message); got.all += (FULL[name] || 0) - SMALL[name]; }
  b ||= await tries(url, 3); return b[0] === 31 && b[1] === 139 ? await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b.buffer;
}
