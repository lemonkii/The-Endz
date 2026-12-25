// The places on the title screen. To add a city: write js/<city>.js with a builder, import it here, and drop `soon`.
import { buildLondon, MOODS as LMOODS } from './london.js';
import se1 from './data/london-se1.js';
export const CITIES = [
  { id: 'london-ps2', name: 'London', kicker: 'Bermondsey, SE1 · 8:47 pm', build: (scene, T) => buildLondon(scene, T, se1), raw: true, moods: LMOODS, spawn: { x: 0, z: 400, yaw: 0 }, osm: true },
  { id: 'newyork', name: 'New York', soon: true },
  { id: 'paris', name: 'Paris', soon: true },
  { id: 'tokyo', name: 'Tokyo', soon: true },
];
// The River, The Streets and The Estate used to be places of their own. All of them stand inside London now, so old links go there
export const OLD = ['river', 'streets', 'estate', 'london'];
export const cityById = id => CITIES.find(c => c.id === id && !c.soon) || CITIES[0];
