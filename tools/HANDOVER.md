# The Ends: handover

Written 24 December 2026, after round 9 (new trees and boats). Everything asked for up to round 9 is finished and live.

**Since then (also live):** one small traffic fix in `js/flow.js`. See "After the move" at the end of `PROGRESS.md`. Then GitHub and phone support (round 10), and a full sweep of the city for texture faults, clipping and planning sense (round 11, commit 3eb1f51), then round 12: red lights fixed, a club you can walk into, wet streets, foxes and a petrol station (commits a08238b and 1a52051). Round 13 (25 December, afternoon) worked through the user's list of 17 things: the Underground, a bike, one London map, London Bridge station, straight kerbs, new buses, people, launderette and more. Round 14 (25 December, evening) made the map real central London, loaded in pieces as you walk: see section 3 and Round 14 in `PROGRESS.md`. **Rounds 10 and later are on GitHub only**, not on the two claude.ai pages.

**To start a new chat, paste this:**

> Read `the-ends/HANDOVER.md` in full, then `the-ends/tools/blender/PROGRESS.md`. This is my London game. Carry on from there.

**Where the files are:** `D:\Le Games\The Endz\the-ends`. The user chose this folder on 24 December 2026. Open new chats in `D:\Le Games\The Endz`.

The copy was missing `assets/london/sheets.glb` and `assets/estate/estate.glb`; both were put back. Every file was compared with the original and matches, apart from the fix above. The live pages match it too.

The game was first built in a temporary workspace belonging to the old chat, and copied here from it. If something seems to be missing, the original is at `~\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\scratch-workspaces\775f7ea9-4e95-444f-923d-00c481836dcc\da995372-211c-45b5-9291-c0da72d92ccd\scratch-2026-12-10-bf223d` until that chat is deleted.

The whole project is about 2.1 GB, roughly half of it backups. It is not a git repository. If `.claude/launch.json` is missing, the preview server is `python -m http.server 8765 --directory the-ends`, run from the folder above `the-ends`.

---

## 1. What this is

A walkable 3D London in the browser, meant to look and feel exactly like two reference videos: PS2-era, realistic but retro, with council estates, the city itself and the famous sights. More cities may follow later.

| Place | Id | What it is |
|---|---|---|
| London | `london-ps2` | The only one listed. Real streets of central London from OpenStreetMap, all of zones 1 and 2: Hammersmith to Greenwich, Hampstead Heath's edge to Clapham (52 blocks, loaded in tiles around you), with all 17 video shots built into it |

The River, The Streets and The Estate were separate places until round 13. Everything in them stands inside London, and their old links open London. Their builders (`river.js`, `streets.js`, `estate.js`) are still used by London.

New York, Paris and Tokyo are on the title screen as "soon". Nothing exists for them.

### Live pages

Both are private to the user (owner only) and hold 67 files each.

| Page | Link | Slug | Live version |
|---|---|---|---|
| The Ends (main game) | https://claude.ai/artifact/PNBRrYUj6pt2WE15EKQZ4s | `b51e18b3-d1b2-42a9-8eff-0ca265484738` | `1798151705-b0c5` |
| The Ends: estate test | https://claude.ai/artifact/Bfr5uKWS7nKgK5s6DaHVEA | `5667e636-7dfa-4e23-b094-a3e9f68e283b` | `1798151703-b384` |

They are identical except for `index.html` and `js/cities.js`. The user approved replacing the main game with this version on 24 December, and both pages have been updated together after each round since.

### Reference material

- Videos: `~\Downloads\` has two files matching `*r07qxo*`: the `.mp4` is clip 1 (shots A–H), the `.mov` is clip 2 (shots I–Q). The names contain two spaces and a `⤓`, so find them with a wildcard.
- **Five more videos (25 December 2026)** "for how i want it to be and the locations too": `D:\Le Games\The Endz\Inspo`. What is in each, and what is built from them so far, is under Round 12 in `PROGRESS.md`. The user said to **ignore the pickups on the floor** in them.
- Blender tutorial by the videos' creator: `~\Downloads\videoplayback.mp4`
- `reference/A.png` to `Q.png`: one frame per shot, 720×1280. `comparisons/`: video and game side by side.
- `STYLE.md`: early notes on the look. `BLENDER_REMAKE_PROMPT.md`: the full brief with the style, all 17 shots, the creator's method, modelling and lighting rules. Where they disagree, the brief wins.

---

## 2. What the user has asked for

In order, in their own words where it matters:

1. A walkable game "identical to this with the style and design", with council estates and the city itself.
2. Fix textures that "flicker and dissapear" while walking.
3. Replicate "the exact style and look"; "identical to the videos", with iconic sights, "eventually there will be other cities".
4. Build the city from real London map data.
5. Remake everything with proper Blender assets, learning from the tutorial video.
6. **"Hard edges"**: no anti-aliasing. This is their choice.
7. Audit for bugs: overlapping yellow lines, clipping buildings, see-through assets, "basic ms paint esque textures", correct shop interiors, sense "from a civil engineer and planner pov". Remove the location text at the bottom right.
8. Fix the traffic. Shops you can enter. Vary the interiors.
9. Overhaul glitched people; footsteps too high pitched; doorframe bug; roads clipping.
10. Real background sounds; a way back to the main menu to change location.
11. Footsteps "too loud now and dont sound realistic quite sharp".
12. Misplaced objects; cars that slide and drift; walk into shops "without it teleporting the player inside".
13. While they were away: carry on auditing, fixing, improving and building.
14. The moped, clothes and building layouts; the finger textures; the rooftop gap people got stuck in.
15. Carry on auditing, fixing bugs and improving.
16. "trees are bugged, boats are just basic too". Done in round 9.
17. This handover.
18. Put it on GitHub with every update, playable on PC and phone through a link; title screen centred for landscape; their Gmail removed from the repo.
19. "do a full sweep and check for any texture bugs or issues and fix as well as if any assets clip or are in places where they shouldnt be", from "a realistic city planning point of view". Done in round 11.

20. "keep improving and building while fixing assets and bugs". Round 12: red lights, Basement Nine.
21. Five inspiration videos, "how i want it to be and the locations too", and "ignore the pickups on the floor in the videos". Round 12 has the wet-street look, the fox and the petrol station. **The other places are not built yet.**
22. A list of 17 things to do while they were away (round 13 in PROGRESS.md has each one). "Make the things on the map as real as what they are in real life where possible from map data", "dont synthesise organic sounds try find real sounds first", "ensure the whole entire of london is explorable". The asset tutorial is now `~\Downloads\PS2 Asset Tutorial.mp4`.
23. "all of london being the main city and central dont include greater london areas e.g. kingston, ilford etc. I want to be able to explore all of central though such as canary, the city, mayfair, etc etc. zones 1 and 2 maybe 3 if possible but not as important as zones 1 and 2. Research london images and layout to make it as 1:1 as possible." Round 14.
24. "fix the outside of the laundrette and any other shops that have this basic exterior they should use the ps2 style". Round 14.
25. "fix the peoples faces to be more like the videos in inspo folder and slightly more realistic". Round 14.
26. "improve the advert assets such as on bus stops or billboards to be more like the ps2 style and not so basic". Round 14.
27. "fix the ads on the tube too as they are basic and dont fit the frame sizing. Also check for any of these basic assets / signs and update them to the style. fix the basic signage for the train stations too as they are basic and also there are quite a few which clip in the station and are in poor locations". Round 14.
28. "make it so you can look around freely on the bike without it moving in that direction. use movement keys for direction and mouse for looking" and "use real images for assets where possible such as the petrol station like the video and the train station signs... get as close as possible without copyright etc". Photos from Wikimedia Commons are used for this, only CC0 or public domain, with real logos, brands and the Underground roundel left out on purpose (the roundel is a registered trade mark).
29. "Finish all blocks then after we can go through each block 1 by 1 and add more detail and fix bugs etc". The numbered list and how to work through it: `BLOCKS.md`, picture `blocks_map.png`.
30. "start with westminster, soho and mayfair after the upload". Round 14 (zones 1 and 2) went live on 25 December 2026, commit 559fbce. Then block 6: see "Block by block: 6" in PROGRESS.md. Block 6 went live the same night, commit ba4c228. Next: block 1 (South Bank and Waterloo) unless the user picks another.
31. "properly build out the landmarks e.g. the big ben to look proper while meeting the current PS2 style from the videos. There shouldnt be basic assets but detailed as possible whilst still being resource effective". All sights remade from real photos, 26 December 2026: see "Landmarks rebuilt" in PROGRESS.md. Live: commits 6f3387d and 69f905a.
32. "now fix all of the bridges and make them realistic or similar to their real life counterpart. some have weird pavements in the middle of the bridge etc or weird islands". Done 26 December 2026, commits `60a93cc` (bridges) and `1fd2751` (flyovers): see "Bridges" in PROGRESS.md. Next: block by block, the user was asked which (South Bank and Waterloo, or Tower Bridge and London Bridge).

All the rest is done. They have not yet said what they think of round 9, or whether the current footsteps are right.

### Permissions they gave

- **Textures:** free CC0 photos from **polyhaven.com and ambientcg.com only**, a few hundred MB in total.
- **Sounds:** CC0 or public domain recordings from **Wikimedia Commons, archive.org and opengameart.org only**, under about 500 MB in total.
- List every downloaded file with its source in `tools/blender/SOURCES.md`. Ask before using any other site.

### Working rules used so far

- Don't copy the videos' characters, graffiti, posters or real brands. Names are invented, with dry British humour (BITZ & BOBZ, Sew What, "MOSTLY BISCUITS" on a container). Real street, area and landmark names are fine. No shop names from OpenStreetMap.
- Never use video frames as textures. Leave out the videos' captions and pickup bubbles.
- Keep "© OpenStreetMap contributors (ODbL)" on the title screen and the big map.
- People in the game are adults.
- Never upload `reference/` or `comparisons/` (frames from other people's videos). `tools/` may go on GitHub: on 26 December 2026 the user said they never asked for it to be kept off ("I don't mind as long as it works and runs"). Take their email address out first.
- Never send the user's email or personal details to outside services. Don't sign in to claude.ai for them.
- They may have their own Blender window open. Leave it alone and run separate headless copies.
- They like short, plain updates and being told honestly what wasn't checked.
- "Vary the offices" and "Buying in shops" were each offered once and passed over. Don't keep offering them.

---

## 3. What the game has now

- **London (round 14):** about 108 square kilometres of real streets, loaded round you in 512 m squares. 130 Tube entrances on 13 real lines. 28 modelled landmarks where they really stand (Big Ben, Parliament, Abbey, Palace, Nelson, St Paul's, Tate Modern, King's Cross, St Pancras, British Museum, Battersea and more).
- **Round your start:** 1,812 shop doors, moving traffic with working traffic lights, trains on the viaduct, people, HMS Belfast, Tower Bridge you can cross, the Tower of London with walk-through gateways, the Shard, Gherkin, St Paul's, the Eye, Big Ben and Canary Wharf.
- **Shops:** 38 different interiors. You walk straight in with no fade or jump. Staff behind the tills.
- **People:** 24 designs with modelled fingers. Press **F** to talk to anyone.
- **Traffic:** cars, cabs, buses and mopeds that roll and steer. They queue behind you if you stand in the road.
- **Sound:** real recordings of traffic, city, river, rain, birds, crowds, dogs and footsteps. The train is built from slowed-down recordings with added clatter, and the siren is computer-made.
- **Trees and boats (round 9):** trees with real trunks and forking branches; river buses, tug and barges, launch, cabin boat, narrowboats, houseboats and HMS Belfast.
- **Basement Nine (round 12):** the club on the high street. Down the stairs to a bar, dancers, a DJ and music.
- **Petrol station (round 12):** BRIMFUL and its shop TANKS A LOT, on the corner of Abbey Street (map 476, 882). Walk in through the sliding doors.
- **Wet streets (round 12):** puddles and long lamp reflections, cones of light under the lamps. London starts just after a shower. Works in all four places.
- **Foxes (round 12):** at night one sits outside the petrol station and two roam (one on phones). They stop, look and run if you come close.
- **The Underground:** real stations, real lines, both directions. Walk down, press F on the platform to choose a different train, ride. Lines in `js/data/lines.js`.
- **Bike (round 13):** B, anywhere outdoors.
- **London Bridge station (round 13):** a hall you can walk through from Tooley Street to St Thomas Street.
- **Map (round 13):** drag, zoom, put a marker down and go there.
- **Rescue:** if you jump somewhere in London with no way out, you go back to where you jumped from.

### Controls

| Key | Does |
|---|---|
| WASD, mouse, Shift, Space | walk, look, run, jump |
| F | talk |
| B | get on and off the bike (W pedal, S brake, A and D steer; the mouse only looks round) |
| V | first or third person |
| T, R | time of day; rain, wet, dry |
| M | map: drag, wheel to zoom, click for a marker, then Go to marker |
| G | list of places to go to (also the only way to Basement Nine, the petrol station and the fox by key) |
| Esc | pause, volume sliders, main menu |
| E | hard or smooth edges (it no longer turns the view) |
| P, J, H | resolution look, wobble, hide the display |

London view keys:

| Key | View | Key | View |
|---|---|---|---|
| 1 | A, estate parade | Shift+1 | K, high street |
| 2 | B, canopy | Shift+2 | M, club queue |
| 3 | G, clothes bank | Shift+3 | J, terraces and arches |
| 4 | H, launderette | Shift+4 | I, rooftop |
| 5 | the arches | Shift+5 | P, cathedral alley |
| 6 | Tower Bridge | Shift+6 | O, rooftop with water tank |
| 7 | Westminster Bridge and Big Ben | Shift+7 | N, roof bar |
| 8 | the City and HMS Belfast | Shift+8 | Q, river walk |
| 9 | Canary Wharf | Shift+9 | L, docks |

---

## 4. How the project is laid out

```
.claude/launch.json        preview server "the-ends", port 8765 (python http.server)
the-ends/
  index.html, js/, assets/ the main game
  yard-test/               staging copy of the test page; uploads come from here
  reference/ comparisons/  video frames, side-by-sides (never upload)
  tools/blender/           everything that builds the assets, plus the tests
  tools/sound/             sound builders and cut passages (npz/)
  tools/osm/               OpenStreetMap fetch and convert scripts, raw data
  tools/backup_main/       the old main game's title page and city list
```

It is plain Three.js 0.160.0 from a CDN. There is no build step for the JavaScript.

### Game code (`js/`)

| File | Job |
|---|---|
| `device.js` | phone or PC, fetching models, loading counter |
| `main.js` | player, camera, sky, moods, menus, view keys, final image pass |
| `cities.js` | the places on the title screen (differs between the two pages) |
| `london.js` | the London map: loads the models, moods, view points (`SIGHTS`), berths (`BERTHS`), boat trips, rescue, `YOUNG` (trees kept small) |
| `shots.js` | the nine clip 2 shots inside London |
| `estate.js`, `streets.js`, `river.js` | the three smaller places |
| `assets.js` | loads GLB files, the PS2-style material, `TINT` per picture, `HOLE` for shop openings |
| `flow.js` | London's people, cars and trains near the player |
| `life.js` | people, roads and tracks shared by all places |
| `signals.js` | traffic lights |
| `shops.js` | walk-in shops |
| `talk.js` | conversations |
| `boats.js` | boats: trips, moorings, foam, lights |
| `club.js` | Basement Nine: stairs, room, people, lights, music |
| `fuel.js` | the petrol station: doors, what is under cover, its people |
| `fox.js` | foxes |
| `tube.js` | the Underground: stairs, station, train, passengers |
| `wet.js` | wet ground (`Wet`), cones of lamp light (`Cones`) |
| `sound.js` | all sound |
| `builder.js`, `world.js`, `textures.js`, `landmarks.js`, `actors.js` | older code still partly used (collision, helpers) |
| `osmcity.js`, `yard.js` | old London generator and the first alley test; not on the title screen |
| `data/` | generated by the build scripts, don't edit by hand |

### Model files (`assets/`)

**Every file must stay under 33,554,432 bytes.** Two are close:

| File | Bytes |
|---|---|
| `london/sheets.glb` (London's pictures) | 33,432,364, **about 122 KB of room left** |
| `streets/streets.glb` | 30,861,452 |
| `london/shots.glb` | 28,834,312 |
| `river/river.glb` | 22,853,608 |
| `estate/estate.glb` | 19,815,980 |
| `london/city.glb` | 19,171,392 |
| `people/people.glb` | 14,148,992 |
| `london/rooms.glb` | 10,302,532 |
| `london/docks.glb` | 8,902,264 |
| `london/landmarks.glb` | 5,471,416 |
| `vehicles/vehicles.glb` | 1,996,072 |
| `london/fuel.glb` | 7,080,192 |
| `london/club.glb` | 4,416,024 |
| `river/boats.glb` | 1,826,676 |
| `london/props.glb` | 1,004,680 |

To add more pictures to London, split `sheets.glb` first.

---

## 5. Building assets

**Tools on this PC:** Blender 5.3.1 at `C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe`; Python 3.13 with numpy, opencv, Pillow and shapely. There is no Node, ffmpeg or sox.

**The method:** real photo textures, shrunk, sharpened and cut to a 256-colour palette; low-poly models; light baked into vertex colours; hard square pixels.

Run everything from `tools/blender/`. The shell scripts need Git Bash.

| To change | Edit | Then run |
|---|---|---|
| London's streets, buildings, objects | `city.py` and the `city_*.py` files it pulls in; map data to blocks: `tools/osm/blocks.py` | one block: `bash blocks_run.sh "i,j"`, all: `bash allblocks.sh 5`, then the net steps in Round 14 of `PROGRESS.md`. **`run_city.sh` and `city.glb` are no longer used** |
| The sights | `tools/osm/sights_geo.py`, then `shot_x.py` (Blender) | writes `sights.glb`, `sights_at.json`; then rebuild the block it stands in |
| Looks of the sights only | `textures_sights2.py`, `3`, `4`, then `sights_a.py`, `sights_b.py`, `sights_c.py`, `sights_parl.py` | `bash lm.sh`; Tower Bridge, the Eye and the City towers: `bash lm2.sh` |
| The Estate | `shot_e.py` | `bash rebuild_places.sh e` |
| The Streets | `shot_s.py` | `bash rebuild_places.sh s`, then `python shots_kit.py` |
| The River | `shot_r.py` | `bash rebuild_places.sh r`, then `python shots_kit.py` |
| Where the shots sit in London | `shots_fit.py` | `python shots_fit.py`, `python shots_kit.py`, then `run_city.sh` |
| Landmarks, street props, street trees | `shot_l.py` (Blender) | then `run_city.sh` |
| Shop interiors | `shopkit.py`, `shopvar.py`, `shop_goods.py` | `bash rebuild_shops.sh <shop names>` |
| People | `cast.py`, `castlib.py`, `textures_cast.py` | `bash cast.sh t`, then copy `people_new.glb` over `people.glb` |
| Vehicles | `shot_v.py`, `textures_moped.py` | `bash rebuild_places.sh v` |
| Basement Nine | `build_club.py` (Blender) | writes `club.glb` and `js/data/club.js` |
| Petrol station, fox | `textures_fuel.py`, `build_fuel.py` (Blender) | writes `fuel.glb`, `js/data/fuel.js`, `fuel_plan.json`; then `python shots_fit.py` and `run_city.sh` |
| Real-photo parts | `textures_fuelphoto.py` (pump, cash machine, paint), `realplate.py` (enamel sign plates), ticket machine in `textures_signs.py`, `scan.py` + `scans.py` (Poly Haven models cut to 60 to 180 triangles) | order: `textures_fuel.py`, then always `textures_ads.py`; `textures_signs.py` (also writes `js/data/letters.js`, the station-name lettering), then `build_tube.py` and `build_station.py` |
| The Underground | `textures_tube.py`, `textures_signs.py` (every sign and Tube advert), `build_tube.py`; where the stairs go: `city_tube.py` (clear of viaducts, tracks and canopy posts) | writes `tube.glb`, `js/data/tube.js` |
| Faces | `faces.py` (used by `castlib.py`) | `bash cast.sh t` |
| Adverts (bus stops, billboards) | `render_ads.py` (Blender, makes the pictures), `textures_ads.py`, `adsheet.py`, `build_ads.py`; where billboards stand: `bill_sites.py` | writes `bill.glb`, `stop.glb`, `js/data/bills.js`. Then `textures_signs.py`, because it uses the same pictures |
| Small old signs (stickers, cash machine, exit signs) | `textures_small.py`, then `reskin.py <file.glb> <picture>` | puts a new picture into a finished model without rebuilding it |
| London Bridge station | `build_station.py`, after `run_city.sh` | writes `station.glb`, `js/data/station.js` |
| Bus, bus stop | `textures_bus.py`, `build_bus.py` | writes `bus.glb`, `stop.glb` |
| Bike | `textures_bike.py`, `build_bike.py` | writes `bike.glb` |
| Kerbs and road shapes | `city_kerbs.py` | `run_city.sh 280` |
| Launderette, and its and the vape shop's boards | `textures_laund.py`, `textures_laundsign.py`, `shot_e.py` | `bash rebuild_places.sh e` |
| Trees | `treelib.py`, `textures_tree.py` | rebuild s, r, e, `shots_kit`, `shot_l`, city |
| Boats | `boats.py` (Blender), `textures_boat.py` | writes `boats.glb` and `js/data/boats.js` |
| Sounds | `tools/sound/build_sounds.py`, `build_steps.py` | then `encode.py` in Blender |

A Blender script runs as: `blender.exe -b --factory-startup --python <file>.py`

Full rebuild order after a tree or shared texture change: textures → `rebuild_places.sh s r e` → `python shots_kit.py` → `shot_l.py` → `run_city.sh 170` → `stage.sh`.

Then **always** run `bash stage.sh`. It copies the game into `yard-test/`. The only differences it should list are `js/cities.js` and `osmcity.js`.

### Traps already hit

- **`shots_kit.py` is plain Python, not a Blender script.** Under Blender it fails with "No module named shots_fit", and London silently keeps the old pieces.
- **`textures_tree.py`** paints bark into one square of `tex/lit_props_l.png`, and `textures_m.py` redraws that picture. `textures_r.py`, `textures_e.py` and `textures_m.py` therefore run `textures_tree.py` at the end. It is safe to run again.
- **`textures_s.py`** overwrites `lit_passage`, `lit_records` and `lit_sf_shut0/1`, which belong to later scripts. Restore them afterwards.
- **Shapely:** `set_precision(.01)` followed by `buffer(-x)` can return empty shapes. It once dropped 168 real buildings. Use `snapped()` in `city.py`.
- **AMD graphics driver:** drops triangles when a shader contains `discard`, so that code sits behind `#ifdef`. The sky must not be depth-tested, but the stars must be.
- **London's prop shader** switches lighting where |normal.y| > .6, so street-tree leaves keep |y| at .5 or below (`settle(..., cap=.5)`).
- **Leaf brightness** is set per place with `TINT` because leaves now carry baked light: Streets 1.7, Estate 1.8, River 2.2, `shots.js` 1.7–2.2, `city.py` 2.5 (green) and .92 (autumn).
- **Look at new models from every side**, not only from the shot's camera. The riverside bough looked right in the shot and wrong from everywhere else.
- **Check the view keys after adding anything large.** HMS Belfast hid the City until that viewpoint moved to (-30, 108).
- Run `sheetaudit.py` after texture changes. It lists clashing pictures.

---

## 6. Testing

1. Start the preview server `the-ends` (port 8765).
2. Open `http://localhost:8765/yard-test/index.html?v=NEW#london-ps2` (or `#river`, `#streets`, `#estate`). **Change `v=` every time**, or the page won't reload. After changing a file, also run `fetch(url, {cache:'reload'})` on it before navigating.
3. In the page: `window.BT = await import('/tools/blender/boot.js?' + Date.now()); await BT.boot()`. It should return `ok 1804` in London and `ok` elsewhere.

Limits: one browser wait is 10 s at most, and one script call stops at 45 s, so split long runs. The pane runs at about 1 frame a second when hidden; use `__ends.frame(n)` and `__ends.sim(steps, dt)` rather than real key presses.

**Pictures** need the receiver running in the background: `python -P receiver.py` in `tools/blender/` (port 8799, saves to `tools/blender/cap/`). It only accepts names A–Q and `t_...`. Stop it when finished.

| Test | How | Round 12 result |
|---|---|---|
| See-through, flicker, ground gaps | London: `looklit.js` `loadViews()`, then `RUN(views)` in chunks of 16. Other places: `BT.placeSweep(260, 24000)` | 1,432 views: 165 with small specks (over 12 px), 16 larger (over 100 px, dark joints under railway decks), 7 faint flickers, 0 ground gaps |
| Traffic | `cars.js` `junctions(flow, 40, 150)`, then `drive(spots, 20, seed)` | 40 junctions, 3 seeds, 0 overlaps, 0 walls, longest wait 20 s |
| Shop doors | `shoptest.js` `through(null, 4, 0..3)` | 1,250 doors, 0 bad |
| Rooftop jumps | `jumptest.js` `jumps(roofs([...]), 20, seed, 12, 17000)` | 80 jumps, none stuck (2 ended on the club's stairs, checked with `club.where`; start from roofs only) |
| Reachable land | `T_.flood(.8)` | 93.5%, none over water |
| Boats | `fleetcheck.js` `check(await mask('/tools/blender/water_mask.png'), 2)` | none leave the water, none touch |
| Talking | `talktest.js` `people(60)` | 60 of 60 |
| People bumping | `people.js` `crowdCheck()` | clean |
| Traffic lights | `redtrace.js` `trace(spots, 60, seed)`: also says what led up to it | 4 seeds, 4,578 passes: none drove through a red (one bus stopped a hair over the line) |
| Basement Nine | `clubwalk.js` `walk({fps, tp, run, rain})`, `past()`; `clubsweep.js` `sweep()`, `rays()` | clean; "people left on" in third person is a false alarm (camera still in the doorway) |
| Petrol station | `fuelwalk.js` `walk({...})`, `flood()`, `chat()`, `sweep()` | clean; third-person camera touches the window frame for up to 3 frames |
| Foxes | `foxtest.js` `foxes(200)` | none in walls, floating, or appearing in view |
| Wet, dry and rain side by side | `wetlook.js` `wetlook(name, views, {modes, mood})` | |
| Object placement | `python propaudit.py`, `python walkwalls.py`, `python dupaudit.py` | no faults |
| Planning sense | `python planaudit.py` (needs `plan_dump.pkl` from a build) | see round 11 in PROGRESS.md |
| Walls you cannot see | `invis.js` `check(0, 36000)`, again from `next` | only the warehouse stair sides, which are fine |
| Against the video | `shotcap.js` `shot(['Q', ...])`, then `python compare_all.py cap cap/cmp.png 1.3 Q` | colours within a few points in the shots compared |
| Pictures in any mood | `looklit.js` `lookLit(name, views, cols, w, h, mood)` | |

Smaller places, about 260 views each: The River has 1 faint flicker, The Streets and The Estate are clean.

| The Underground | `tubetest.js` `ride({start, hops})` | all 8 stops, 0 faults |
| Bike | `biketest.js` `bikes(24, 14)` | no walls, never indoors |
| Tube stairs | `under.js` `clash()`: anything solid in the way. Also LOOK down every flight (`lookLit` from `T.toAt(stop, -2.2, 0)`): `clash` cannot see a track or path laid over the hole | 128 entrances |
| Down in a station | `under.js` `below(name, stop, views)` | |
| Streets anywhere | `placeviews.js` `places(name, [[label, x, z]])` | |
| People close up | `lineup.js` `lineup(name, [names])`, `rider(name)` | |

**Always test once with sound playing** (press the real start button, or `new Sound(...)` and call `update`). The other tests run silent. In round 13 a fault that only showed with sound on was live for about ten minutes and froze the game.

The boat test was not rerun in rounds 12 and 13 (boats were not touched). Against the video, dry: J, K, L and M are within a few points of colour; turn rain off first, because London starts wet. Lamps now have cones of light in the dry too, as in the newer videos.

Old red errors in the browser console that mention `soundtest.js` come from an earlier test, not from the game.

---

## 7. Updating the live pages

1. `bash stage.sh`.
2. Call `list_files` and `get_artifact` for both slugs. Check the versions still match section 1, and compare the sha256 values with `yard-test/` to see what changed.
3. Upload only changed files with `publish_files`, from `yard-test/`, giving `base_version`. **At most 64 MiB per call**, so split it. Each call returns the version the next one needs.
4. Leave `index.html` and `js/cities.js` out unless they changed. If they did, the main page's come from `the-ends/` and the test page's from `the-ends/yard-test/`.
5. Upload to both pages, send the code last, then check the online sha256 values against the local files.
6. Write the new version ids into `PROGRESS.md` and section 1 here.

**claude.ai public link:** 3D model files are served as downloads there, and visitors on a public link don't get them, so nothing would load. Use the GitHub link for sharing.

### GitHub: do this with EVERY update (the user asked for it on 24 December 2026)

- Repo: https://github.com/lemonkii/The-Endz (public). Play link: https://lemonkii.github.io/The-Endz/ (GitHub Pages, branch `main`, folder `/`).
- The user wants every update uploaded there, playable on PC and phone.
- `python tools/publish/publish.py "what changed"` does it all: remakes the phone models that changed, copies only the game's own files into `D:\Le Games\The Endz\site`, checks them for personal details, commits and pushes. Add `--dry` to try it. (On 25 December `--help` was taken as a real upload; anything but one message and `--dry` now uploads nothing.)
- Never commit from the `the-ends` folder itself. `tools/`, `reference/`, `comparisons/`, `yard-test/` and these notes stay off GitHub.
- The site folder commits with GitHub's no-reply address. Keep it that way: the repo is public.
- The two claude.ai pages were left as they were (without phone support) when this was set up. Update them only if the user asks.

### Phones and tablets

- `js/device.js` decides: a touch screen gets `LITE`. `?lite` or `?full` in the address forces one. It also fetches the models, with a loading counter and retries, and falls back to the full model if a light one is missing.
- `tools/publish/lite.py` makes `assets/lite/*.glb` (half-size pictures, packed) and `js/data/sizes.js`. `stage.sh` and `publish.py` both run it. London is about 45 MB on a phone instead of 156.
- An iPhone reads at most 16.7 million pixels from one picture. London's ground map is 17.3 million, so the light `city.glb` carries it as plain bytes.
- A slow phone (26 fps or less) steps down by itself: small things drawn nearer, then the water mirror stops, then a smaller picture (`EASE`, `easeOff` in `main.js`).
- Not yet tried on a real phone.

**Live since 24 December 2026.** All 82 game files served by the link matched this PC, and London was played from it at PC and phone size. After a push GitHub takes a minute or two to rebuild the page. Browsers may then keep old files for up to 10 minutes (`max-age=600`), so a player can briefly get old or mixed files: wait and reload. The GitHub sign-in is saved on this PC; if it runs out, a "Connect to GitHub" window opens and only the user can sign in, so run the push in the Terminal panel then.

---

## 8. Known leftovers

- Never tried on a real phone. After round 12 the GitHub page was loaded up to its title screen; the tests ran on the PC's copy, and the online files match it.
- Some pavements at crossings are only about 1 m wide, as the map has them.
- Changing place from the main menu was never tried on claude.ai itself, because the built-in browser isn't signed in. If a button does nothing there, reloading and picking again should work.
- Nobody has confirmed by ear that the sound levels are right. Claude can measure sound but not hear it.
- About half the close-up views around the riverside trees show small see-through specks, all under 100 px.
- Shops with their shutters down can't be entered. Flats' lobbies and the station's street windows are pictures. Offices have either a real shop or blinds down.
- London is all 52 blocks of zones 1 and 2. Zone 3 is not in: it would roughly double the download again, and the site may only be 1 GB.
- The ground is flat everywhere, so Holborn Viaduct and similar short bridges are ordinary crossroads.
- The docks of the video stand on their own at x = 12000, apart from the real Canary Wharf, and the Tube doesn't go there. The platforms at London Bridge main station can't be reached.
- Boats can't be boarded. Nothing can be bought.
- Purbrook Street is one car at a time, coming out only: a shop corner pinches it.
- Cars and people can appear or vanish far off (about 170 m or more).
- The docks, Canary Wharf and St Paul's aren't in their exact real positions, some buildings are lowered to keep views open, and Canary Wharf's towers change size with the viewpoint.
- The tower block and twin blocks near the terrace views are invented, to match the video. The real railway there is much wider than in the video and hides most of the arches.
- The road surface changes colour where the estate's street meets London's.
- London starts with about 120 MB (45 on a phone) and then loads about half a megabyte per square as you go.

### Ideas if the user asks what's next

- More cities (New York, Paris, Tokyo are placeholders).
- Boarding boats or riding buses.
- **The other places in the inspiration videos** (list under Round 12 in `PROGRESS.md`).

---

## 9. Where to find more

- `tools/blender/PROGRESS.md`: the detailed log of every round, including fixes, numbers and reasons. Read this second. Parts headed "IN PROGRESS" are old and finished; each is followed by a note saying so.
- `tools/blender/SOURCES.md`: every texture and sound with its link and licence.
- `tools/blender/backup_v1` to `backup_v15`: files as they were before each round.
- `tools/blender/scratch_backup/`: one-off helper scripts.
- The full original sound recordings (about 940 MB) are only in a temporary folder and may vanish. The cut passages the game uses are safe in `tools/sound/npz/`, and the links are in `SOURCES.md`.

33. "I'm going to turn my pc off. What can you do without blender or my pc on? I want to fix any bugs mentioned and also there's a lot of spots where things don't make sense, e.g. London Waterloo station is labeled on the map but yet is just a big load of garages in the game or random pavements and roads where they shouldn't be etc." 26 December 2026, DONE in the cloud on the branch `claude/stoic-gauss-9rn21k`, see "Places" at the end of PROGRESS.md for what was and was not checked. It was: (a) every big railway station and other named place on the map must look like what it is, Waterloo first (London Bridge station got its hall in round 13: same way); (b) a sweep for pavements and roads that make no sense (start with tools/blender/sliveraudit.py, 278 thin strips); (c) known bugs: off-licence (-6134, 5001) and tailor (-4736, -4598) cannot be entered, a car touches the wall at the foot of the Silvertown ramp (5980, 1489), no traffic on the flyovers, a bus clips a wall near (-3829, -509). Commit 1fd2751 (flyovers) is live but was not yet tested on the live link.

34. "When did I say I don't want them on GitHub? I don't mind as long as it works and runs" 26 December 2026: they never had; the old rule was Claude's own. The build tools and map data are now on the branch `build-tools` of lemonkii/The-Endz (commit ff56cd4, `tools/README.md` says how; `D:\Le Games\The Endz\build-copy` is its working copy). Block -1,0 was built there from scratch and matches this PC's (1,080 shops); not yet tried on Linux. `main` is still the live site. If a cloud session changes `tools/` on that branch, copy those changes back here before building on this PC.

35. "Start in cloud but also note this for next session: is it possible for you to build what is actually on the maps in the game e.g. Putney Bridge has a rowing club / sailing area which isn't in the game and many many more example of things which aren't there but they are on maps online, same with Waterloo station which is overground and underground. Or is the maps API / data too limiting and doesn't have enough data? if so do this for the whole map" 26 December 2026, DONE for the kinds listed as "shown properly" in `tools/PLACES.md`; the same file lists what is still rough or missing, and what to do next.
   - The data is not the limit: `tools/osm/raw/b_*.json.gz` (OpenStreetMap, 784,222 things) has it, the build ignores it. See with `python tools/osm/placecount.py` (counts for the whole map) and `python tools/osm/placecount.py <x> <z> <metres>` (everything named near a point).
   - Putney (about x -9900 to -9400, z 4000 to 4550): ten or so boathouses in a row, the public slipway and Putney Pier are all in the data. `kind()` in `tools/osm/blocks.py` turns `building=boathouse` into a garage.
   - Waterloo (block -1,0, about x -2446, z 433): the map has one station building of 58,007 m2, which `kind()` makes a 'roof', and the railway below it (`viaMass`, `viaDeck`) is drawn as rows of brick arches: those are the garages the user sees. Wanted: a real station you can walk into (concourse, platforms and trains under the roof, the arch entrance) joined to the Tube station below, which has its own entrances in the data. London Bridge station (`STHALL` in city.py) shows how one hall was made. The same for every other big station.
   - For the whole map: go through the counts by kind, make each kind that is missing or wrong once (boathouse, slipway, pier, platform, sports pitch with its markings, playground, bandstand, marina, stadium, museum, monument and so on), then place it wherever the data has it. Then block by block for the special places.
   - Limits to be honest about: the data gives outlines, names, kinds and often heights, hardly ever what a front looks like or how a building is laid out inside. Real club and business names on signs stay out (invented names); street, area, station and landmark names are fine.

36. "do these updates to the map in each block like we agreed before. we will go through each numbered block 1 by 1 and add more detail and things which should be there etc." 26 December 2026. The numbers are in `BLOCKS.md` and `blocks_map.png` (in `tools/` on the branch `build-tools`). Order: 1, 2, 3 and so on; 6 (Westminster, Soho, Mayfair) had one pass on 25 December, so look at it again for what request 35 asks. For each block: compare it with the real place, add what the map data says is there and the area is known for, fix what clips, is bare or makes no sense, test doors, walls, Tube stairs and traffic, tick it off in BLOCKS.md, tell the user, go on to the next. Then: "this will happen tomorrow not on the cloud session". So NOT a job for the cloud session: do it on the PC together with the user, when they are back, starting at block 1. First bring in what the cloud session made for request 35 (its own branch, made from `build-tools`), so nothing is built twice.
