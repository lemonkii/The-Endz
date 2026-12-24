// The places on the title screen. To add a city: write js/<city>.js with a builder, import it here, and drop `soon`.
import { buildEstate } from './estate.js';
import { buildStreets } from './streets.js';
import { buildRiver, MOODS } from './river.js';
import { buildLondon, MOODS as LMOODS } from './london.js';
import se1 from './data/london-se1.js';
export const CITIES = [
  { id: 'london-ps2', name: 'London', kicker: 'Bermondsey, SE1 · 8:47 pm', build: (scene, T) => buildLondon(scene, T, se1), raw: true, moods: LMOODS, spawn: { x: 0, z: 400, yaw: 0 }, osm: true },
  { id: 'river', name: 'The River', kicker: 'The River Walk · 9:38 pm', build: buildRiver, raw: true, moods: MOODS, spawn: { x: -486, z: -360, yaw: -1.66 } },
  { id: 'streets', name: 'The Streets', kicker: 'Dray Street · 8:47 pm', build: buildStreets, raw: true, spawn: { x: 8, z: 4, yaw: 0 } },
  { id: 'estate', name: 'The Estate', kicker: 'Down the parade · 1:12 am', build: buildEstate, raw: true, spawn: { x: -9.4, z: -18, yaw: -0.75 } },
  { id: 'newyork', name: 'New York', soon: true },
  { id: 'paris', name: 'Paris', soon: true },
  { id: 'tokyo', name: 'Tokyo', soon: true },
];
export const cityById = id => CITIES.find(c => c.id === id && !c.soon) || CITIES[0];
