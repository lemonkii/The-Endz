// Run in any page of the local game: works out, with the game's own code, which roads and turnings of the whole of London a car or a bus fits through, and what each traffic light stops.
// const m = await import('/tools/blender/netready.js?1'); m.go(state) -> cap/t_net_ready.json (receiver.py must be running); then tiles.py
import * as THREE from 'three';
import { Flow } from '/js/flow.js';
import { Signals } from '/js/signals.js';
import { Phys } from '/js/builder.js';
export async function go(S = {}) {
  S.at = 'fetch'; const [N, cb] = await Promise.all([fetch('/tools/osm/blocks/net_raw.json', { cache: 'reload' }).then(r => r.json()), fetch('/tools/osm/blocks/col_all.bin', { cache: 'reload' }).then(r => r.arrayBuffer())]); const C = new Float32Array(cb), phys = new Phys();
  for (let i = 0; i < C.length; i += 7) if (C[i + 5] < 1.2 && C[i + 6] > .5) phys.add(C[i], C[i + 1], C[i + 2], C[i + 3], C[i + 4], C[i + 5], C[i + 6], 'city');
  S.at = 'ready'; await new Promise(r => setTimeout(r, 30)); const f = new Flow(new THREE.Scene(), {}, [], N.roads, []); f.ready(phys); S.left = f.left; S.at = 'signals'; await new Promise(r => setTimeout(r, 30));
  const lanes = f.pack(), sg = new Signals(new THREE.Scene(), null, N.sig, f, false), heads = sg.heads.map((h, i) => [...N.sig.slice(i * 5, i * 5 + 5), h.on ? h.on.l.id : -1, h.on ? Math.round(h.on.s * 10) / 10 : 0]);
  S.lanes = lanes.length; S.heads = heads.length; S.lost = heads.filter(h => h[5] < 0).length; const t = new TextEncoder().encode(JSON.stringify({ lanes, heads })); let b = ''; for (let i = 0; i < t.length; i += 32768) b += String.fromCharCode(...t.subarray(i, i + 32768));
  S.kb = Math.round(t.length / 1024); await fetch('http://127.0.0.1:8799/t_net_ready.json', { method: 'POST', body: 'x,' + btoa(b) }); S.at = 'done'; return S;
}
