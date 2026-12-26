# Audit and fix: where it stands (23 Dec 2026)
Request: audit and fix bugs (crossing yellow lines, clipping buildings, flicker, see-through assets incl. the electrical box, flat MS-paint shops such as BITZ & BOBZ), Blender method for assets, remove bottom-right location text, correct shop interiors, sensible planning/highways layout.
## Done
- City (city.py, city_roads, city_marks, city_edges, city_routes): buildings do not share space; roads trimmed round buildings; yellow lines follow kerbs; bridge footways clear of railings; footpaths stay off the carriageway; stray tarmac slivers removed.
- Cracks: walls overlap by a hidden strip behind the join (city.py wall(lap=True)). Estate, Streets, River, yard and landmarks: every solid surface gets a back in js/assets.js loadKit(url, true). Street props are drawn double-sided already: do NOT seal them.
- Shops: shopkit.py (rooms), shop_goods.py (stock), textures_k.py, render_shops.sh -> shop_raw/, textures_shops.py -> tex/lit_shop_*.png. Estate has real rooms; city and high street use Blender pictures of the rooms.
- Location text removed.
## Build
render_shops.sh, textures_shops.py, run_city.sh 280, rebuild_places.sh [e s], stage.sh (copies to yard-test/).
## Checks
boot.js (boot, placeSweep), audit.js (sweep, reach), londontest.js (flood, runs, soak, popin, flicker, train).
Main game artifact: do not touch until the user approves. Video shots I-Q in London: not approved yet.

## State after the audit (23 Dec 2026)
- Plain ground layer 10 cm under the city (and under estate/streets) hides hairlines between tiles.
- Bays (city_roads.py kerbed/inroad): only where the street follows the real kerb and is not bending; 196 left, worst strays under 10 cm on average (bay_check.py). Yellow lines stop short of crossings, bays and stops.
- People (js/life.js stroll): keep .5 m apart, fall in behind, sidestep where the pavement is clear, turn back when blocked. Check with people.js crowdCheck.
- Launderette front room rebuilt (shot_e.py laund, textures_l.py).
- Sweeps: London 1,324 views: 176 with >12 see-through px, 8 >100, 11 faint flicker, 0 ground gaps. Estate 401: 0 see-through, 2 faint flicker (+2 false ones inside a 30 cm gap at x 4.8-6.4, z 0). Streets 400: clean. River 261: 12 faint flicker.
- Known: vehicles clip now and then; London street shops are pictures of modelled rooms; only the launderette can be entered.
## Nine more video shots in London (24 Dec 2026)
- shots_fit.py holds every placement (PL), plot outline (LOCAL), height cap for views (CAPS) and the high street carriageway (ROADKM, CORR must overlap it: a slit grows a kerb). It writes js/data/shots-map.js. shots_kit.py cuts the pieces from streets.glb and river.glb into assets/london/shots.glb. Then run_city.sh (about 2 min). js/shots.js puts people, cars, train, boat, doors and cameras in.
- K, M Tower Bridge Road. J, I, O by Crucifix Lane. P alley with the dome. N, Q, T Chambers Wharf (T = foot tunnel to L). L docks, east of the map. Keys Shift+1-9 = K M J I P O N Q L.
- Checks: plots.js (sweep, reach), look.js (pictures), spill.py (kit ground over city ground), walkwalls.py, probe_roads.py, trace_roads.py. backup_v1/ = files before this step.
- Final numbers: 1,328 London views: 161 with >12 see-through px (thin edge lines), 10 >100, 10 faint flicker, 0 ground gaps. 93.8% of land reached, 0 over water, docks and roof bar sealed.
- Known: no traffic over Tower Bridge or in Purbrook Street; towers change size with the viewpoint; J has a warehouse where the video has terraces.
- Roofs: city walls are hollow, so city.py fill() makes every building within a running jump of the I and O roofs solid (35 buildings). js/london.js landed()/shut(): after a drop of more than 2.5 m into a closed yard you go back to where you jumped from; key jumps and doors are skipped (moves over 3 m in one step).
- Final build sweep: 1,328 views, 164 with >12 see-through px, 12 >100, 10 faint flicker, 0 ground gaps. 400 roof runs: nobody trapped. 18 keys and 4 doors fine. Traffic tests must put the player on the pavement: in the road, cars queue behind them.
- Uploaded to the test page 24 Dec 2026. Main game not touched; needs the user's yes.
- Main game replaced with this version 24 Dec 2026 on the user's yes (old version 1797339272-9806 is in its history; old title page and city list in tools/backup_main). Root index.html and js/cities.js are now the main game's own.

## Traffic (done after the main game was replaced)
- js/flow.js (London streets) and Roads in js/life.js (docks, River, Streets): exact vehicle boxes, look ahead along the own path, junctions entered only when clear and with room to leave, stop lines set back from turning vehicles, hard guard "never into anybody". Roads.plan() finds where two paths swing into each other.
- flow.ready() leaves out turns a car or bus cannot fit; `F.left` = [lanes left out, too narrow, ms].
- city.py: the map's gatehouses at both ends of Tower Bridge were built as brick blocks across the road: removed. city_routes.py: bridge road joined under the towers, hairline gaps joined (Upper Thames St, Crucifix Lane, Threadneedle St...). Neckinger's reversed one-way fixed.
- Purbrook Street joins Riley Road; its mouth is pinched to 4.4 m by the shop on the corner, so it is one car at a time, coming out only (no way in from Tower Bridge Road, no buses). Streets from 5.15 m wide now carry cars (was 5.5): 793 edges, was 635.
- Roads (docks, River, Streets): a vehicle that reaches the hidden end of its path leaves the map (`c.out`) and returns when the start is clear; waiting in the road there used to lock everything.
- Checks: cars.js (drive, jams, every). Old code, 59 junctions x 150 s: 162 overlaps, 7 walls, longest stop 150 s. New, 75 junctions x 100 s: 0 overlaps, 0 walls, longest 43 s once (0 of 24 repeats over 28 s). stand.js = someone standing in the road. Ignore 'walls' 4.7 x .2 at the docks: the players' invisible map edge.
- backup_v2/ = files before this step.
- Uploaded: test page 1798075960-b443, main game 1798075964-2fe4 (before: 1798072868-b7ba, 1798073324-0abb).

## Shops you can enter (24 Dec 2026)
- shopkit.py rooms carry collision, hinged doors, staff and customer spots; plans.py + plancheck.py check the floor plans. build_rooms.py -> assets/london/rooms.glb + js/data/rooms.js (16 trades). shot_e.py -> js/data/estate-shops.js. js/data/street-shops.js = the high street's 49.
- Estate: 7 true walk-in shops (+ launderette), doors swing. London (1,220) and The Streets (49): js/shops.js fades you into that trade's real room set at the shopfront; HOLE in js/assets.js hides city geometry inside it.
- city.py keeps bins 2 m from shop doors (39 dropped). textures_k.py: smaller paint chips.
- Checks: shoptest.js (through = in and out of every door, along = walk past, audit = see-through indoors, sheet = pictures). Final: 4 of 1,220 London doors blocked, 1 of 49 in The Streets, 0 of 408 walk-pasts pulled in. Sweep 1,328 views: 154 >12 px, 12 >100, 10 faint flicker, 0 gaps. Traffic 0 overlaps.
- The preview pane runs at ~1 fps in the background: test with __ends.frame(n), not real key presses.
- backup_v3/ = files before this step.
- Uploaded 24 Dec 2026: test page 1798078602-f278, main game 1798078626-1166 (before: 1798075960-b443, 1798075964-2fe4). Over 64 MiB in one call is refused: send new files first, then the rest.

## IN PROGRESS: vary the interiors (paused 24 Dec 2026, PC shut down)
Goal: one shop name = one window picture = one room. 38 interiors (16 old + 22 new) instead of 16. Live pages are untouched (test 1798078602-f278, main 1798078626-1166); game files in js/ and assets/ are still the uploaded version.
Done:
- shopvar.py: the 22 new rooms (grocer2 ... records2; list = shopkit.ALLK[16:]). shopkit.Shop has .trade for the sign; base rooms and estate plans unchanged. plans.py + plancheck.py: all walkable, nobody in furniture (pub2's customer moved after the check: rerun).
- textures_v.py: 12 new walls/floors (shop_wall*, brick, paper, boards, lino*, tile*, carpetg) and tex/shop_signs3.png (12 rows: grocer3 offy3 barber3 tailor3 pound2 maureen2 fone2 books2 cabs2 cash2 saffron2 records2).
- render_shops.sh: 36 of 38 pictures in shop_raw/ redone. LEFT: `bash render_shops.sh kebab books`. Nobody has looked at the new pictures yet.
Next:
1. Render kebab, books; look at all *_in.png; fix ugly rooms. 
2. build_rooms.py (already uses ALLK) BEFORE city.py -> rooms.glb, rooms.js.
3. textures_shops.py: VAR must use each name's own picture (front(n, ...)), signs for the 12 new names from shop_signs3 row i; old 10 from shop_signs2.
4. city.py: SHOPS, WANT, RETAIL get the new names; ROOMS keeps the full name (drop .rstrip('23') there only). sheets.glb must stay under 32 MiB (was 28.06 MB, about 12 x 350 KB to add).
5. js/shops.js: STAFF by trade (kind without 2/3), staff and customers picked by place. 
6. shot_s.py F_: alternate cabs/tailor/saffron/books/cash/dots with their 2 (6 new pictures at most: shots.glb limit 32 MiB, was 30.96 MB); write js/data/street-shops.js with the new kinds; rebuild_places.sh s, shots_kit.py.
7. Checks: shoptest.js through/along/audit/sheet, window picture beside room for all 38, 1,328-view sweep, traffic, 18 keys, four places. stage.sh, advisor, then upload: rooms.*, shops.js, city.glb, sheets.glb in ONE call, streets/shots/street-shops in a second.
backup_v4/ = files before this step.

## IN PROGRESS (24 Dec, second request): four bug fixes BEFORE the interiors
User's list: people glitched -> overhaul; footsteps high pitched; hole in vape shop door beam; estate street does not join London's roads (4 corners).
DON'T run build_rooms.py or textures_shops.py until these are uploaded (half-done interiors would mismatch).
Plan: life.js (root height per rig, flat feet, stride), main.js (footstep synth), new cast.py replacing shot_p.py's person() (same 16 names, rigs, bones), shot_e.py beam, city.py road taper at estate ends + exact clip in london.js.
Helpers: cast.js (cast studio sheet), snap.js (contact sheet of views); receiver recv7.py on 8799.
backup_v5/ = files before this.
Done so far: shader holes = AMD driver drops patches when a shader contains 'discard' -> assets.js/london.js use #ifdef CUT / HOLED, shops.js carve() swaps only meshes at the room. life.js walk_ (foot IK, per-person heights, skirt bones skirtF/skirtB: need the new people.glb). main.js stepSound. NEXT: cast.py + castlib.py (new people), then city.py joins.
24 Dec: people DONE (cast.py + castlib.py + textures_cast.py, `bash cast.sh t`, then copy people_new.glb over people.glb). Next: test hole fix + footsteps, then road joins.
24 Dec: HOLES solved for real: the sky was depth-tested as the first draw (main.js sky depthTest:false; stars must KEEP the test). Control: old sky 21/24 bad, new 0. Road joins done (city.py taper, shot_e.py straight cut + setts). Next: footstep spectra, full tests, stage, upload.
24 Dec: all four fixes tested in the root copy (sweep 156/12/10/0 vs live 154/12/10/0, flood 93.9%, 42 traffic spots 0 overlaps, 305 doors 2 blocked, 4 places load). audit.js updated for two-material props. Known, pre-existing: see-through spot in pub (-944,1.5,409.7), cabs, tailor -> do with interiors. Next: stage.sh, upload test then main (<64 MiB a call), then interiors.
fridge header z-fight fixed in shopkit.fridge (estate rebuilt; London rooms.glb still old until build_rooms runs)
24 Dec: FOUR FIXES UPLOADED. test page 1798128136-694c, main game 1798128159-09ba (8 files each; footsteps now .036 walk/.055 run/.08 landing; fridge z-fight fixed; clothing uv inset; hood closed). NEXT: vary the interiors (section above); build_rooms.py / textures_shops.py may run again now.

24 Dec (interiors): all 38 pictures rendered and looked at; textures_shops, city.py, shot_s.py, shops.js wired (HANDS = staff by trade). One command rebuilds it all: `bash rebuild_shops.sh [names]`. Tested in root copy: Streets 49/49 doors; London 1,305 of 1,308 usable (3 on the map border, now closed). Fixing: poster backs, mirrored covers, Dog-Ear table. Next: re-test (doors, audit, sweep, traffic, 18 keys, four places), stage.sh, advisor, upload rooms.glb rooms.js shops.js city.glb sheets.glb (one call <64 MiB), then streets.glb shots.glb street-shops.js estate.glb (two calls).
24 Dec (interiors): ALL TESTED in yard-test/ (staged = root): London 1,280 doors all enterable (7 need a step round a post/passer-by), Streets 49/49, along 428 walks 0 pulled, sweep 157/12/10/0, 20 traffic spots 0 overlaps, 18 keys ok, estate/streets sweeps clean. After ST.audit re-run boot() (it changes SK). NEXT: upload: call 1 = rooms.glb rooms.js shops.js city.glb sheets.glb; call 2 = streets.glb shots.glb street-shops.js; call 3 = estate.glb (estate-shops.js if changed). Test page base 1798128136-694c, main 1798128159-09ba.
24 Dec: Sew What restocked with cloth bolts (bolts(), tex shop_cloth), pub2 fire = glow_embers (textures_w.py), barber3 records removed. Rooms + city rebuilt after that; then upload (3 calls per page: rooms.glb rooms.js shops.js city.glb sheets.glb / streets.glb shots.glb street-shops.js / estate.glb).
24 Dec: BUG found: Shop.tb drew boxes relative to the previous piece (27 pieces in 18 shops misplaced, also in the LIVE version). Fixed in shopkit.py (tb resets then restores the matrix); glow_embers exempt from the hole in js/assets.js (assets.js must be uploaded too); plank "pictures" are mirrors now. NEXT: rebuild_shops.sh chips kebab books cabs cash records offy2 offy3 chips2 kebab3 fone2 pub2 pub3 cabs2 cash2 saffron2 tailor3 records2 dots2 barber3, stage, look at each, test, upload.
24 Dec 16:40: rebuild running with all misplaced pieces fixed (also cabs poster). bounds check = scratch bounds.py (only the barber's pole may be outside). After it: stage, look inside the 18 shops, doors test, sweep, upload INCLUDING js/assets.js and estate.glb.
24 Dec 16:48: varied interiors UPLOADED to both pages (test 1798130871-a620; main = last of 3 calls after 1798130897-dea3). Tests: sweep 157/12/10/0, doors 1,280 (7 need a step round something), Streets 49/49, no console errors. Known leftovers: cash pallets have plain dark sides; tarmac colour changes at the setts band at the estate's ends.

## Sound and main menu (24 Dec 2026)
- js/sound.js: footsteps bus + city bus (limiter, .46 cancels its make-up gain). City bed, 6 vehicle voices (tyres + engine), train, river, rain, birds (grey mood), crowd talk, one-off passes / siren / dog. Indoors = low-pass. world.indoors(x,z,y) and world.wet(x,z) feed it.
- Levels, 150-1200 Hz band: before the last +25% on steps: steps -31 dB, city bed about -38, bus alongside -24; master 1.5. Test: tools/sound/soundtest.js.
- Cut passages are in tools/sound/npz; the full recordings are linked in SOURCES.md. Rebuild: build_sounds.py <folder with npz/ and out/> then encode.py in Blender.
- Pause screen: Carry on / Main menu / two sliders (localStorage ends.vol). mainMenu() keeps the place loaded; another place = hash + reload, sessionStorage ends.place as backup. lock() falls back to the pause screen if the browser refuses the mouse.
- Uploaded 24 Dec: main 1798133470-a2a4, test page 1798133434-b3d7 (58 files each). Place switching tested locally and in a sandboxed test frame (tools/sound/frame.html), not yet on claude.ai.
- Footsteps, second go: user found the louder synthetic ones too loud and sharp. Now real recordings (tools/sound/build_steps.py -> step_*.mp3, six per file, .7 s apart), 16 ms rounded start, highs rolled off, walk .115 / run .16, stride 1.35 / 2.05 m (was 1.02 / 1.75: 3 steps a second).

## 2026-12-24: objects, cars, walk-in shops
- Footsteps: softer real recordings (tools/sound/build_steps.py), already on both pages.
- Objects: `city_place.py` (run from city.py after city_edges.py) checks every street object by its real footprint. 8,580 objects, 0 in road/walls/water/each other/doorways. Check with propaudit.py.
- Cars: wheels roll and steer, body follows the back axle (flow.js, life.js, shots.js, streets.js). Tyre treads in shot_v.py were inside out: fixed. Check with cars.js, carfeel.js.
- Shops: no teleport. shops.js opens up to 3 nearby rooms behind the real doors; assets.js/london.js cut the block open there (HOLE) and `roomed()` shows a room only from inside or through its own front. About 40 shops with no space for a room are shuttered. Check with shoptest.js (through, along, audit), roomfit.py.
- Results: London doors 1,241/1,241, Streets 49/49; 75 junctions 0 overlaps; 1,432 street views 157 >12px, 16 >100px, 10 flicker, 0 ground gaps (live before: 173/18/10/0).
- Backup from before this round: backup_v6/.

## 24 Dec evening (user AFK: "carry on auditing, fixing, improving, building")
- LIVE before this: main 1798136907-30bb, test 1798136897-7a18 (objects, rolling cars, walk-in shops, lamps out of the road).
- Traffic lights work: js/signals.js (NEW file, in stage.sh), flow.js, london.js, props.glb with dark lenses. Test: sigtest.js obey(spots, sec, seed): 850 crossings, 3 past a red; drive 75 junctions 0 overlaps, longest wait 32 s.
- city.py: windows run round curved walls (round_face, chains), narrow walls get cropped windows (CROP), walls behind something low get windows from 3.6 m up, narrow bits of offices are cladding; stock.png less blotchy (textures_s blot=.3; that script also overwrites lit_passage, lit_records, lit_sf_shut0/1, which belong to later scripts: restore them after running it).
- Railway arches: render_arch.py (Blender: motors, brewery) -> textures_arch.py -> lit_viaduct2, lit_viaduct3; city.py arches() picks one per bay.
- city.py caches cut and triangulated ground in cache_tri.pkl: build 80 s instead of 117. backup_v7/ = files before this.
- Sweep 1,432 views: 158 >12, 16 >100, 9 flicker, 0 ground gaps (live 157/16/10/0). Doors 155/155 sampled, flood 93.9 %.

## Round 3 (LIVE 24 Dec 2026)
- Main game version 1798138950-55f5, test page 1798138941-8b42. Changed: js/estate.js, estate.glb, river.glb, shots.glb.
- Estate: 9 more residents walking, 5 parked cars, lamps off by day, 10 cm gap closed.
- `textures_dock.py` (run AFTER textures_r.py): dock sheds and roadside flats remade from photo materials.
- River railing raised to z .216 (just above the coping): flicker 12 views -> 2.
- `shots_kit.py` stores identical pictures once (road_hs, cut_tree). shots.glb 33,275,612 B; limit 33,554,432 B.
- Next ideas: talk to people / buy things; more dock variety; make shots.glb smaller before adding more to it.

## Round 4 (LIVE 24 Dec 2026)
- London offices remade: `render_office.py` (Blender rooms: lit, dark, lobby) -> `textures_office.py` -> sheets lit_oconc, lit_opod, lit_opale, lit_onear, lit_ot1, lit_ot2, lit_offg2. `OFFICE`/`SHIFT` in city.py. Old flat office sheets now only on far towers (shots, landmarks).
- `shot_r.py` `snap_u`/`CLEAN`: sheds and flats end on clean cuts, no sliced doors. `textures_r.py` now runs `textures_dock.py` itself.
- landmarks.glb rebuilt (old lit_wharf copy clashed). `sheetaudit.py` lists clashing pictures; run after any texture change.
- SIZE LIMITS: sheets.glb 33,365,684, shots.glb 33,275,332, limit 33,554,432. Split a file before adding more sheets.

## Round 5 (LIVE on both pages): estate walls and matching the video
- `render_flats.py` (8 rooms, lit/dark) -> `textures_flats.py` (lit_deck, lit_modern, lit_back). `lit_t0` no longer used on city blocks. More lit terrace windows (textures_s.py), paler dome and browner alley brick (textures_r.py), dock block uses lit_onear (shot_r.py).
- main.js: `toe` corrects night skies (the last pass lifts dark tones); violet retuned to shot K; new mood `magenta` for shot I (streets.js, london.js MOODS).
- Checks: 1,432 London views 159/16/9/0; 40 junctions 0 overlaps 0 pops, longest wait 35 s; 138 doors + 49 Streets doors fine; River 2 faint flickers; Streets one 6 px gap; Estate clean.
- Backups in backup_v7 (`*_r4.py`, main.js, river.js, textures_*.py, old sheets).

## Round 6 (LIVE on both pages): council walls, docks towers, skies
- `textures_flats.py` now also draws lit_council_a/b/w and lit_panel (windows at the old positions because of CROP). Docks towers lit_t0..t3 paler with more lights. Skies: each mood has its own `hor`. `shots_fit.py` CAPS lowers the block that hid the skyline from shots O and J. One shop facing a wall 2 m away is shuttered (city.py, near -249,504).
- Checks: all 1,242 London doors walked, 0 bad; 1,432 views 160/17/9/0; traffic 40 junctions 0 overlaps, 0 pops, longest wait 26 s; Streets/River/Estate as before.
- Left: moped, clothes and building layout differ from the video; far strip windows on lit_near/lit_pod/lit_conc/lit_pale towers.

## Round 7a (people and moped, LIVE)
- cast.py builds people.glb (24 people): fingers are modelled (`Body.finger`, `grip=1` for the rider), `leg='wide'`, `tee`, `mask`. New: navy, silver, river, halter, jacket, trackie, washed, boots. textures_cast.py paints them; castlib.hands is the hand picture.
- textures_moped.py + shot_v.py: navy moped, front axle .66. castview.html = close-up viewer for people and vehicles in any pose.
- Backups in backup_v8/.

## Round 7b (building layouts, LIVE)
- shots_fit.py: `J3` plot (second terrace), `ADD` (slab behind it, two point blocks for shot I; invented, not in OSM), `TANK`, `STACK`. shots_kit.py `put()` moves single pieces: tank, works chimney, track gantries.
- shots_kit.py now writes shots.glb AND docks.glb (the L_ pieces); london.js merges them. Keep every file under 33,554,432 B.
- Trains: blue one way, red the other (vehicles.glb trainr_*, flow.js Line).
- BUG FIXED: shapely set_precision(.01) followed by buffer(-x) returned empty shapes and dropped 168 real buildings. Always use `snapped()` in city.py.
- shotcap.js shot(['J',...]) = side-by-side captures. Backups in backup_v9/.
- DONE: the slot at (-225.5, 548.1) off the shot O roof. The rescue in london.js (shut, landed) now covers drops over 1.2 m, in stages and onto roofs, and leaves you alone if you can walk back. Test with jumptest.js, which must run the world tick too. After the slab trim the sweep, 40 junctions and all doors were rerun.

## Round 8 (squares, Tower of London, talking people, LIVE: main 1798148114-f75a, test 1798148120-43ea)
- city_commons.py (exec'd from city.py, skipped with BARE=1): lamps, ceiling lights (`tube`, HALO.tube in london.js), marked bays with parked cars, trees with benches. "unlit paving" is printed each build: 52.8% -> 7.9% of paving.
- Tower of London: style 'castle' (tb_stone, leaded windows, slits, battlements set back flush and closed underneath). GATES in city.py cuts the Byward and Bloody Tower gateways; walkable land 92.3% -> 93.3%. The audit still counts open backs under the arches (covered by the wall in front, looked at close up).
- js/talk.js: press F (phone: Talk) near anyone. Lines by trade, doorman, queue, phone, sitting, rain, street. `heed` (called from life.js) stops and turns people. Staff get `p.role` in shops.js. Test: talktest.js people(n).
- backup_v11/ = files before this round.

## ROUND 9 (24 Dec 2026): trees and boats
- Trees: `treelib.py` (tube, grow, settle), pictures from `textures_tree.py` (cut_tree, cut_autumn, bark; paints bark into one square of lit_props_l.png; safe to re-run). Used by shot_s, shot_r, shot_e, shot_l. Leaves carry baked light, so tints went UP (streets.js 1.7, estate.js 1.8, shots.js cut_tree 1.8 / cut_tree_s 1.7, city.py cut_tree 2.5 / cut_autumn .92).
- `tree_q` (bough over the riverside lamp) is one real limb with side sprays; spray() keeps it off the lamp and towers in shot Q. Look at it from the side too, not only from the shot camera.
- Boats: `textures_boat.py` -> `boats.py` -> assets/river/boats.glb + js/data/boats.js; js/boats.js runs the fleet (trips, moored, wakes, lights). River: river.js. London: BERTHS (boatberths.py) and trips in london.js. Shot Q's boat starts at (1072, 614), 13 degrees right of the view.
- Tests: fleetcheck.js (boats off water / touching / fastest turn).
- Rebuild order: textures_tree, textures_boat -> rebuild_places.sh s r e -> `python shots_kit.py` (plain Python, NOT Blender) -> shot_l (Blender) -> boats (Blender) -> run_city.sh 170 -> stage.sh.
- Checks: 1,432 views 158/13/9/0; 40 junctions 0 overlaps, longest wait 17 s; 1,250 doors 0 bad; 80 jumps 0 stuck; land 93.4%; talk 60/60; trees cost under .3 ms a frame.
- LIVE: main 1798150403-a88b, test page 1798150402-f5a0 (67 files each). The City view key moved to (-30, 108) because HMS Belfast hid the skyline; YOUNG in london.js keeps the tree in shot O small.

## Handover (24 Dec 2026)
- Start with ../../HANDOVER.md. New in the project: receiver.py (screenshot receiver, saves to cap/), looklit.js (lookLit, loadViews), sweep_views.json (the 1,432 London test views).

## After the move to D:\Le Games\The Endz (24 Dec 2026)
- The copy had lost `assets/london/sheets.glb` and `assets/estate/estate.glb` (only in the root game; yard-test/ had them). Restored, sha256 same as the live main page. `.claude/launch.json` recreated in the folder above the-ends.
- Red lights: in the cases traced, vehicles had just been put down on the road (respawn out of sight, or everyone after a jump) at 70 % of the road's speed, sometimes 1-3 m from a red line. `Flow.ease()` in js/flow.js now starts them no faster than they can stop from. obey(40 junctions in pairs, 60 s): 6 of 1,142 before, 1 of 2,333 after (a moped at -62,952, 6.3 m/s). Not traced, but the same stop line showed up before the fix too, and 6.3 is the usual starting speed: probably put down late in amber, which S.go/S.stop let through. If it matters, treat any light but green as a stop in ease(), then rerun obey and drive.
- Also run after it: drive(40 junctions, 20 s) 0 overlaps, 0 walls, longest wait 16 s; four places loaded before the fix, London and its 18 views after it. Not re-run: sweeps, doors, jumps (nothing they test changed).
- LIVE on both pages (js/flow.js only): main 1798151705-b0c5, test 1798151703-b384 (before: 1798150403-a88b, 1798150402-f5a0). backup_v13/ = flow.js before.
- plancheck.py, sheetof.py and textures_spray.py still save preview pictures to the old chat's temporary folder; change the path before using them.

## Round 10 (24 Dec 2026): GitHub and phones
- tools/publish/: lite.py (phone models), publish.py (copy, check, commit, push), snap.js (still pictures for comparing two versions). See HANDOVER.md section 7.
- london.js: uCuts, uTs and uGain are now one `uSheet` vec3 table in the vertex shader (108 entries instead of 324), because phones have little room for them. SHEET = picture size of one sheet (512 on PC, 256 on phones).
- main.js: touch known from the start (a plain click used to open the game paused), touchcancel, visible stick, Go to list, tap closes the map, message when graphics memory runs out.
- Checks: PC stills of 6 London views identical to the version before; ok 1804 on both; four places in phone mode, portrait; landscape phone mode in London only (play, title screen, map, menu, Talk) plus the Estate title screen; all four places on PC; 53 London shop doors with phone models 0 bad. Browser pane only: it copies a phone's size and touch, not its speed or memory.
- backup_v14/ = js and index.html before this round.
- Title screen centred for landscape at the user's request (24 Dec 2026): controls list three pairs wide, dark glow behind the text, short phone screens hide the "soon" places. Checked at 1920x960, 1280x640, 740x360 and 375x812.

## Round 11 (24-25 Dec 2026): full sweep for texture faults, clipping and planning sense
Asked for: "a full sweep ... texture bugs ... assets clip or are in places where they shouldnt be ... from a realistic city planning point of view". LIVE on GitHub, commit 3eb1f51. The two claude.ai pages were left alone.
- Ground (city.py): open tarmac only where a car can drive (`ACC`), 826k -> 518k m2. The rest is paved squares, closed courts or cobbles (Tower). Lawns under 35 m2 dropped.
- Buildings (city.py): upright strips behind wall joins; parapets left off under an upper part (1,297 doubled walls flickered); stretched windows and bricks fixed; canopies never over a road; roof plant lined up; 31 tiny free-standing buildings are 2.9 m kiosks; doors facing a wall are shuttered; air-con only on real walls; the building over the alley at (509.6,-1043) raised to 2.9 m.
- River wall: was missing beside a road at the bank (522,-142), 53 m of nothing over the water. Now closed unless the road carries on as a bridge.
- Streets: signalled crossings must run pavement to pavement (118 -> 113); give-way lines only in the mouth of a side street (44 kept, 96 moved, 63 dropped); parking only where a car can get in and over 14 m from water; trees clear of walls, lamps and crossings; shelters and postboxes at the kerb.
- shots_fit.py: 5 invisible walls left from the separate scenes removed (up to 56 m long).
- london.js: city material is DoubleSide with `BACKS` (inside faces at 16% brightness), so hairline joints look dark, not like sky. Still needed after the strips: view 1042 shows a white dotted seam without it. Costs 0-0.7 ms a view at 1280x720 on this PC; not measured on a phone. Shops look the same from inside with and without it (8 trades).
- planaudit.py before -> after: parked where no car could drive in 62 -> 0; parked on the river walk 37 -> 0; parked inside the Tower 12 -> 0; trees grown together 104 -> 0; tree trunk under 2 m from a wall 151 -> 53 (all 1.9-2 m); lamp heads in trees 59 -> 15; shelters off the kerb 14 -> 0; postboxes 9 -> 0; air-con on nothing 5 -> 0; crossing landings on something 56 -> 35 (some are the middle of dual carriageways, some are real pavements about 1 m wide). "Raised block resting on nothing" 7: the ones at (115,-155) and (39-46,-172) are the Tower gateways, looked at.
- New tools: planaudit.py, texaudit.py, dupaudit.py (buildings inside each other), sweepshots.js (contact sheets), invis.js (walls you bump into but cannot see; it flags the warehouse stair sides at (-120..-115, 593..600), which are fine), sweep_offroad.json (330 spots off the roads). backup_v15/ = builders and js before, base_v15/ = old plan and audits.
- Tests on the final build: see the table in HANDOVER.md. Off the roads (330 spots): 0 holes, 0 flicker over 100 px, 34 with backs over 12 px (4 over 100), nearly all in the Tower; 12 looked at, nothing to see. Phone mode (740x360): all four places load.
- Red lights: 40 junctions, 60 s, seeds 3, 7, 11: 3 of 1,507 at junctions and 1 of 1,856 at crossings. Old build, same seeds: 3 of 1,611 and 0 of 2,042. Another run of 24 spots had 3 of 385 at junctions. Slightly worse or luck, not settled; (77,418) came up twice. flow.js and signals.js did not change. Causes not traced.
- Test mistakes to avoid: reach() with .8 m steps skips through thin walls (now .4) and once made The Streets look open at the ends: it is sealed. SOL entries with `x` are outlines that are never drawn. A jump that ends "stuck" may only be a small yard.

## Round 12 (25 Dec 2026): red lights, the club, wet streets, foxes, petrol station
LIVE on GitHub: a08238b (red lights, club), 1a52051 (the rest; its label just says "Update the game", because publish.py took --help as an upload. Fixed). backup_v16 = before the round, backup_v17 = the club state.
- **Red lights:** fixed in flow.js and traced with the new redtrace.js. None drove through in 4,578 passes.
- **Basement Nine:** build_club.py -> club.glb, js/club.js, js/data/club.js. Tests clubwalk.js, clubsweep.js. Rain no longer falls inside shops.
- **Wet streets:** wet.js. Weather is 0 dry, 1 raining, 2 wet (R cycles). London starts wet; the video view keys A-Q switch to dry, to match the videos. The three small places pass their lamps as `lampList` (not `lamps`: main.js already uses that name in London). Costs under 0.2 ms a frame here.
- **Foxes:** fox.js. A running fox may cross a low wall and picks the most open way out. Saved view "a fox in the rain".
- **Petrol station:** textures_fuel.py, build_fuel.py, fuel.js; plot in shots_fit.py as 'F'. city.py cuts the kerb where a dropped kerb starts and ends (DROPCUT). site_find.py finds free plots for new places.
- **G** opens the list of places on a PC. Tested with a stand-in for the mouse lock, because the built-in browser can't lock the mouse.
- **Inspiration videos** (Inspo/, user: "for how i want it to be and the locations too"; "ignore the pickups on the floor in the videos btw"):
  - @r07qxo (petrol station at night): BUILT.
  - @lostwifi.era (London): wet terrace street with fox BUILT. Not yet: Tube carriage, greasy-spoon cafe, Westminster with phone box, Camden high street, park with lake and deckchairs, pub crowd at golden hour, South Bank with silver statue performer, Tower Bridge at night behind a cab, chicken shop, top deck of a bus in the rain.
  - @_kyjhi (Birmingham): not yet. Disc-covered curvy building with footbridge, viaduct, corner pub with painted wall, office bridge over a road.
  - @saveroomlofi (neon casino resort): not yet. Slot machines, purple and blue palms, moon, water, neon hotel.
  - @byhato_ (Tokyo): not yet. Rainy bridge with sports cars, car park with tower view, electronics district by day and night, scramble crossing, old lantern street with pagoda, bridge girders.
- Asked the user which place comes next.

## Round 13 (25 Dec 2026, afternoon): the user's list of 17 things
Asked for in one message while the user was out: one London map, camera snaps, launderette, dry/wet choice, draggable map with safe teleport, buses, Tube, bus stops, people, kerbs, shop pop-in, a bike, petrol station, shops that don't open, London Bridge station, real club music, all of London walkable, real sounds first. LIVE on GitHub: e27b75f, 36acdba, 47c6b35 and the one after. backup_v19 = everything before the round (js, assets, tools, tex).
- **One London.** cities.js lists only London; old links (#river, #streets, #estate) open it. streets.glb and river.glb are no longer uploaded. The other files (streets.js, river.js, estate.js) are still imported by London.
- **Camera.** main.js: huge single mouse reports are thrown away (`mouse`), E no longer turns the view, number keys are ignored while walking, the view glides up kerbs (`eyeOff`), and in third person posts and trunks no longer push the camera (`camSolid`).
- **Ground.** `sky_` = the player's choice (pause screen: As it comes, Dry, Wet, Raining; also R), kept in localStorage `ends.ground`. Saved views use `sceneWeather`, which gives way to it.
- **Map.** `MAP`, `openMap`, `mapPin`, `mapGo` in main.js. `world.safe(x, z)` in london.js finds the nearest place to stand: not water or building, headroom, clear of walls, and a way out (`shut`). 400 random clicks: none bad. js/data/sights.js (tools/osm/names.py) = real names of public places.
- **Shops** stand up at 38 m (24 on phones), 7 at once (4 on phones): `OPEN` in assets.js. It was 13 m and 3. Costs about .15 ms a frame.
- **Kerbs.** city_kerbs.py draws every road as a strip along its centre line; the old way cut the road back from each building, so kerbs copied every bump. Wiggles 6,576 -> 1,464 over 162 km of kerb. kerbtest.py + kerbtry.py + kerbplot.py try ideas quickly.
- **Arches.** The lit "motors" and "brewery" arches were only pictures. 34 are now shops with rooms (`ARCHSHOP` in city.py). None if a wall stands within 3.2 m.
- **Offices.** Their lit receptions were pictures with painted doors, on Snowsfields, St Thomas Street and all over the City. `office_ground` in city.py now makes every other stretch along a street a real shop (if there is paving outside and room behind), and textures_closed.py gives the rest dark glass with the blinds down (the old lit pictures are in tools/blender/own/*_lit.png). 1,760 fronts plus the arches now open, 1,229 before.
- **London Bridge station.** city.py: `STHALL` is a hall through the brick mass from Tooley Street to St Thomas Street, `STEDGE` its outer walls -> station_plan.json -> build_station.py -> station.glb, js/data/station.js. Rebuild order: run_city.sh, then build_station.py.
- **The Underground.** city_tube.py puts eight stairs next to the real entrances (tools/osm/fetch_tube.py). textures_tube.py, build_tube.py -> tube.glb, js/data/tube.js; js/tube.js runs it. One station model is moved to whichever stop you are at; the stops change over in the dark of the tunnel (300 m, a multiple of the 10 m tunnel pattern). `world.before` moves the train before the player each frame. Collision: `Walls.at` in shops.js asks tube, then club, then rooms. Test: tubetest.js `ride({start, hops})`.
- **Bike.** B. main.js `bike`, `steerBike`; textures_bike.py, build_bike.py -> bike.glb; pose `cycle` in life.js. Test: biketest.js.
- **Buses and stops.** textures_bus.py, build_bus.py -> bus.glb (replaces cars.parts.bus) and stop.glb (`stops` in london.js, the nearest 9 stood up).
- **People.** peoplelib.py: sharp creases in `folds`, muted worn colours in `person`. cast.py: half the padding, slimmer sleeves, four new people in suits (28 in all). life.js: `weight_` (weight on one leg), a gait of their own.
- **Launderette.** textures_laund.py (run at the end of textures_e.py): photo surfaces in the video's own colours (compare with reference/H.png). shot_e.py: soap machine clear of the washers, three wall dryers.
- **Petrol station.** Photo surfaces under every sign and panel, modelled nozzles and hoses, guard hoops.
- **Sound.** Seven real CC0 tracks (`TUNES`, `jukebox` in sound.js; the dancers follow each one's beat), a Highbury & Islington platform recording, real rail joints, siren, bicycle. Only the door pips are made in code. tools/sound/cut_round13.py cuts them. Python cannot check archive.org's certificate on this PC; use curl.
- **Traps:** a picture name must be unique across every kit, because assets.js keeps one material per name (`glow_tube` was taken; the Tube uses `glow_loop`). `own //` comments in the middle of a line eat the rest of it.
- **Fault that went live (47c6b35, about ten minutes):** sound.js used an undeclared variable, so the game froze once sound started. Every test ran silent and missed it. Fixed in 7af5314. Test with sound on before each upload.
- Checks on the final build: all 1,812 shop doors, 0 bad; all 8 Tube stops, 0 drift; traffic 40 junctions, 0 overlaps, 0 walls, longest wait 16 s; red lights 2 seeds, 1,412 passes, 0 run; bike 20 rides, 0 faults, never indoors; reachable land 93.5%, none over water; 50 views at the stations, 0 gaps, 0 flicker; launderette walked through both rooms (estdoors.js flagged it once because of a passer-by); planaudit 16 shop doors onto a road (37 before the round), 22 crossings landing badly (35 before); propaudit, walkwalls, dupaudit clean; `safe` 220 clicks, all with a way out; started with sound on, every saved view visited, no errors.
- On builds from earlier in the round, not repeated on the last one: the picture sweep (1,120 of 1,432 views: 15 with specks over 100 px and 5 faint flickers, much as before; one of the views is now inside a wall), talk 40/40, club walk, jumps, phone size 844x390.
- Not done: boats, the video comparison (A to Q), a listen to the sound levels, a real phone.

## Round 14 (25 Dec 2026): real zones 1 and 2, loaded in pieces
Asked for: all of central London (zones 1 and 2; Canary Wharf, the City, Mayfair ...), as near 1:1 as possible, from real layout and pictures. `backup_v20/` = everything before this round.

**How it works now**
- The map is a grid of blocks of 2009.4 x 2155.6 m (tools/osm/grid.py; block 0,0 = the old map, same coordinates). city.py builds ONE block (`BLOCK=i,j`) and files its pieces into 512 m tiles; tiles.py lights and packs them into assets/london/t/*.bin; js/tiles.js loads those within 620 m of you (420 m on phones) in workers and drops them again. city.glb is no longer used.
- **Build order:** `cd tools/osm; python fetch_grid.py` (map data) -> `python sights_geo.py; python names_all.py` -> `cd ../blender; python -u build_changed.py 3; python nets.py` (blocks.py, roads_all.py, city.py for every block that has data, nets.py; about 150 s a block, 5 at once) -> in the game's page `(await import('/tools/blender/netready.js?1')).go({})` with receiver.py running -> `bash net.sh`. One block: `python blocks.py i,j`, then `bash blocks_run.sh "i,j"`, then the last three steps.
- **Landmarks:** shapes from the map's own 3D pieces (sights_geo.py), dressed in shot_x.py -> sights.glb. landmarks.py keeps the city's own buildings out of the way and says what is solid. sights_at.json (written by shot_x.py) goes into world.json. Run sights_geo.py BEFORE blocks.py and shot_x.py after it.
- **Tube:** js/data/lines.js = the real lines; stations the city lacks are skipped. Signs are painted on canvas per station. F on the platform = a different train next.
- The docks of the videos stand at x = 12000 (DOCK), out of the real map's way.
- **Tests:** reload.js (fresh load), sights.js + looklit.js (pictures of the sights; a view that starts inside something is moved outside), seam.js, seamwalk.js, tubetest.js `ride({start, hops})`, biketest.js (waits for tiles now), boot.js placeSweep.
- **Map data:** overpass-api.de is often full and says big automatic jobs should not use it. fetch_grid.py waits as long as it asks. A bulk copy (Geofabrik) would be another site: ask the user first.
- **build_changed.py N** makes the data for every block, then builds only the blocks whose data or roads changed (N at once, lowest priority). allblocks.sh does all of them.
- **Run the tools/osm scripts from tools/osm** (they read and write relative paths). From another folder sights_geo.py finds nothing and writes empty files.
- **Fixed on the way:** a bridge only climbs when it has 130 m in a line to do it, others are level roads; a pavement mapped beside a road bridge joins that bridge; the Eye's legs are no longer buildings; parks' lakes have their own water; the map no longer closes itself when the browser refuses the mouse just after M; the edge of the map only stops you (it used to move you 2 m, sometimes into a house); a marker among closed yards takes you to the nearest street.
- **New tests:** kit.js `all()` (loads the lot after a reload), pins.js `pins(n, seed)` (real clicks on the big map), into.js `into(x, z, ms, seed, spread)` (runs and jumps at walls; reports only places you cannot leave), streets.js (stand in named places), farsweep.js (holes, back faces and flicker anywhere).
- **Painted houses:** textures_painted.py colours lit_stuc pink, blue and yellow; city.py `PAINTED` says where (Notting Hill, Primrose Hill, Camden). New sheets must be added LAST in city.py: finished blocks remember sheet numbers, and tiles.py takes the list from the home block, so rebuild (0,0) after adding one.

**Basic shopfronts replaced (asked for with a picture of the launderette)**
- Launderette: both bays are now built from shopkit parts in shot_e.py `laundfront()`, with a worn board from textures_laundsign.py (which also makes the vape shop's `vape_sign` and `vape_board`). The flat glow_red / glow_laund_* / glow_vape_sign fronts are out of estate.glb.
- Petrol station and Underground/London Bridge boards: `worn()` in textures_fuel.py and textures_tube.py puts panel joints, drips, dirt and rust on the lit sheets glow_fuel and glow_loop. js/tube.js multiplies the same dirt over the station names it paints.
- Rule: anything named `glow_*` is drawn unlit, so a flat colour there always looks basic. Signs are either lit boards from textures_k.py `sign()` or glow sheets that went through `worn()`.
- Also fixed: adverts on the sides of the Tube entrances were buried in their own backing panel; a strip of floor in London Bridge's hall was laid twice and baked black (hallfloor.py lists the floor's light).
- Looked at in the game: one of each of the 38 kinds of shop, plus the estate parade, petrol station, Tube entrance, station hall and club.

**Faces (asked for: "more like the videos in inspo folder and slightly more realistic")**
- `faces.py` paints and shapes them, used by `castlib.py`. `bash cast.sh t` writes people_new.glb; copy it over people.glb.

**Adverts and signs (asked for with pictures of the petrol station and a Tube entrance)**
- Every advert is a small rendered scene (`render_ads.py`) with worn print on top (`textures_ads.py`). Bus stops carry 8 designs, chosen by the stop's position: 2,009 stops, evenly spread, neighbours differ as often as chance.
- Tube: `textures_signs.py` makes posters, carriage cards, the map and all lit signs; `signlib.py` builds a frame round each picture at the picture's own shape, so nothing is stretched or cropped by a frame. Station names were buried in the curved ceiling and now sit on the wall; js/tube.js paints the names on the worn plate.
- London Bridge station: pictures keep clear of gates, shutters and ticket machines; signs hang over what they point to; no canopy posts in the two entrances (`_way` in city.py).
- Last flat signs (window stickers, cash machine, club exit, OSTLER) aged by `textures_small.py`, put in with `reskin.py`.

**Tube entrances in bad places (fixed)**
- 8 stood in or under viaducts, and about 29 had railway tracks, a footpath or a canopy post over the stairs, so you could not see or use the way down. `city_tube.py` now keeps off viaducts, tracks (`bed`) and posts (`_seen`), and paths are cut out round the hole. 21 blocks rebuilt.
- `clash()` missed the second kind because tracks and paths are not solid. Look at pictures of all 128 after moving any.

**Real photos, bike, map edges**
- Bike: keys steer, mouse only looks.
- Every Tube entrance is on ground joined to a road (`tubereach.py` checks it offline in 5 s). 130 stations; Regent's Park and Goodge Street now have one; nine stations that no train called at were added to their real lines.
- Station signs from a real 1930 enamel plate, ticket machines and petrol pumps from photos.
- `city_edges.py`: scenery beyond the edge of the map used to run 300 m past each corner. At 6 inside corners it stood on real streets next door (it buried Hampstead station), and neighbours along a straight edge doubled each other's. `ends()` stops it. All 22 edge blocks rebuilt. This scenery is not solid and is not in the ground plan, so no walking test sees it: check pictures at the inside corners.

**Round 14 is LIVE (25 Dec 2026, commit 559fbce).** Checked first: six inside corners from the air, 24 rebuilt Tube entrances, tubereach (130 of 130), sound-on run locally and on the live link (Westminster, Hampstead, Notting Hill, Canary Wharf, Brixton, club, bike), no errors.

## Block by block: 6, Westminster, Soho and Mayfair (block -2,0)
- Survey of 28 real spots found one cause for most faults: shops only went on main roads, and a wall only counted as a front if a road cell faced it. So Soho, Chinatown and Covent Garden had service doors, and walls facing squares, parks and pedestrian streets were brick backs.
- `city_fronts.py` (rule for every block, takes effect when a block is next rebuilt): each real shop on the map goes to its nearest wall that faces a street; pedestrian streets, public paths and parks (from osm/raw) count as something to face. `python city_fronts.py i,j` says what it would do.
- `west_plan.py` -> west_plan.json (real places of theatres, lanterns, gate, pillar, Cenotaph, gates, market) -> `shot_w.py` -> west.glb, west_at.json, west_solid.json (SHIP=1 writes to assets/london). Pictures: `textures_west.py`.
- Five West End shops, kinds ending in 4 (kebab4 dots4 pound4 pub4 tailor4): signs `textures_v4.py`, rooms in `shopvar.py`. Their sheets are LAST in the order: finished blocks remember sheet numbers. tiles.py now takes the longest order and stops if two blocks disagree.
- Never start two builds of the same block at once: they write the same files.
- Whole shopping streets: `SHOPST` in city.py turns houses into shops where the map has more than 8 shops within 35 m (street without cars) or 50 m (main road). Block 6 went from 1,721 to about 4,750 rooms.
- Three scenes from the London video, js/scenes.js: deckchairs and picnic by St James's Park lake (with Buckingham Palace behind), after-work crowd outside The Idle Ferryman in Soho, tourist and red phone box on Parliament Square. New poses in life.js: lounge, cross, deck, pint, snap (`LOW` = poses near the ground). The scene places depend on the block's plan: after a rebuild check the pub still stands where west_scenes.json has it.
- Still to come from that video: cafe, bus top deck in the rain, Camden high street, South Bank statue performer, Tower Bridge behind a black cab.
- **Block 6 is LIVE (commit ba4c228).** Final checks: 4,743 shop doors (3 failed in the pass, all 3 opened 9 times out of 9 on their own), 10 Tube stairs clear, traffic at 6 places 0 overlaps (one bus clips a wall at (-3829, -509)), 142 of 144 seam crossings (the other is a lamp post), talked to someone in each new pose, "go to" list, sound on in 8 places, phone size on the PC. Not checked: a real phone, the sound levels by ear.
- blockdoors.js: every shop door in a block. Lines for scene people: `at_park`, `at_pub`, `at_phone` in talk.js, chosen by `p.scene`.

## Landmarks rebuilt (26 December 2026), for "properly build out the landmarks e.g. the big ben to look proper"
- Every sight is dressed from a CC0 photo: sheets in `textures_sights2.py` (Parliament, Big Ben), `textures_sights3.py` (Abbey, St Paul's, Palace, Albert Hall, Battersea, British Museum = sight_cols, National Gallery, Natural History Museum, King's Cross, St Pancras), `textures_sights4.py` (monuments, Harrods, Cathedral, Tate, BT Tower, O2, Tower Bridge = lit_tbr, Eye pods, Westminster Bridge).
- Shapes: `shot_x.py` runs `sights_parl.py`, `sights_dress.py` (tools: dress a wall in bays, column, pilaster, pediment, statue, strip; `arc=` carries a picture round a curved wall), `sights_a.py`, `sights_b.py`, `sights_c.py`. A sight in `REDO` has all its default faces replaced.
- **bash lm.sh** rebuilds sights.glb (10 s), **bash lm2.sh** rebuilds landmarks.glb: Tower Bridge, Eye, Shard, Gherkin, Cheesegrater (`shot_l2.py` = the second half of shot_l.py). Both end with `shrink.py` (WebP, 8-bit normals and colours), which more than halves the file. Normals must stay tightly packed Int8, or three r160 cannot read them.
- `planpic.py <sight> out.png` draws a sight's plan. `cap/shoot.js` + `cap/stk.py` take and stack pictures.
- Solid parts that the map does not have (steps, lion plinths, the monuments themselves) are `MORE` in `tools/osm/landmarks.py`; `ALSO` in sights_geo.py is where the city must leave out small buildings; `CUT` opens the ways through Admiralty Arch.
- `city.py`: outside the home block a bridge's piers are no longer land (trees and railings stood on them).
- **Vanishing pieces fixed** (js/london.js, was live since round 14): each chunk's bounding sphere and box were in shader units (centimetres) while its place is in metres, so three.js culled by the wrong sphere. About 7 in 100 chunks could vanish from some angles (a stretch of Westminster Bridge's road did), and the rest were hardly ever culled. Now in metres: draw calls went from 448-766 to 159-343 a frame, and shops.js cuts the right walls for a room.
- Westminster Bridge (`wbridge` in sights_c.py) follows the edges of city.py's own deck; city.py leaves out its stone parapet there (`WBD`), keeps the collision. Steps you can climb must rise less than about .45 m: the memorials' collision steps are half the height of the drawn ones.
- city_commons.py puts a tree and benches on open paving: not on Tower Bridge's piers.
- After a second look: Big Ben's lower corners used a strip of the photo with a deep shadow in it (`c0`, `c1` in `bigben`), One Canada Square has its own steel sheet (`lit_ocs`, `steel_ocs`), Admiralty Arch's ceiling and inner walls are plain blocks at an even scale, three garages in front of the O2 are out (`ALSO`).
- River walls stood across the road at 16 bridge ends (the map's bridge stops short of the bank): `longer()` in city.py carries each bridge on 7 m when the walls are cut. Eight blocks rebuilt.
- Checks: 12,460 shop doors in six blocks (one 20 cm hop, fine on three retries), every new step climbed by the player, Marble, Wellington and Admiralty arches walked through, traffic at 4 places 0 overlaps, Tube ride Westminster to Embankment, phone size 58 fps by Big Ben, sound-on in both versions.
- Known leftovers: the big brown block opposite Big Ben (Portcullis House) and other ordinary buildings round the landmarks still use general styles.
- Found on the way, for the block-by-block pass (all older than this round): St Pancras Way canal bridge, Camden: a parapet stands across half the road at (-3960, -3753); a statue blocks the door of the chicken shop at (4489, 443), Canary Wharf; the tailor at (-4736, -4598), Chalk Farm side, is in a gap too narrow to enter.
- Doors in the eight blocks with new bridge ends: 4,878, those two bad. Nine of the ten bridge ends walked are clear.

## Bridges (26 December 2026), for "now fix all of the bridges and make them realistic or similar to their real life counterpart"

- **What was wrong:** dual carriageways drawn as two roads with pavement and lamps between them (London, Blackfriars); the width changing at every map piece (Lambeth, Chelsea, Albert, Putney); separate mapped footways outside the wall (Blackfriars, Putney, Chelsea); bridge piers left as little railed islands; on the canals the map has two bodies of water on top of each other and one of them cut pavement strips across the road; low buildings standing over Waterloo Bridge, London Bridge, Newham Way and Barking Road.
- **`../osm/bridges.py`** is the one table of the Thames bridges: line, carriageway, deck, piers, lamps. `city.py`, `city_roads.py`, `city_more.py` and `../osm/roads_all.py` all use it. Run it alone (<1 s) to write `bridges_geo.json` for the models. Real widths where found: Blackfriars 32 m, Lambeth 18.3 m with an 11 m road, Vauxhall 24.4 m, Battersea and Albert about 12.5 m, Putney 22 m.
- **`sights_br.py`** (run from shot_x.py, `bash lm.sh`, 11 s) builds 21 models: Waterloo, Blackfriars, Southwark, London, Lambeth, Vauxhall, Chelsea, Albert, Battersea, Wandsworth, Putney, Hammersmith, both Golden Jubilee footbridges, Millennium, and the railways Hungerford, Cannon Street, Blackfriars, Grosvenor, Cremorne (Battersea Railway) and Fulham. They are looks only; walls and floors are the city's. Textures: `textures_bridges.py` (`cut_brg` railings, `cut_brs` arch fillings, `sight_brg` plates, `sight_brt` stone and gilding).
- Hammersmith is for walkers only, as in real life. Westminster and Tower Bridge keep the models of the landmark round.
- **Checks to rerun:** `python bridgeaudit.py [i_j ...]` (paper check after a build or `DUMP=1`: is there road all the way, does anything stand in it; before this round 111 faults, 10 stray patches, 91 walls, list in `logs/bridges_before.txt`), `python bridgepic.py out.png x,z,halfwidth ...` (plan pictures), `python bridgewalk_list.py` then `(await import('/tools/blender/bridgewalk.js')).run(from, to)` in the game (292 walks, 29 km: both pavements and the road of every bridge).
- Also fixed on the way: Great Wharf Bridge (Canary Wharf) had no middle, `through()` adds it; the north pavement of Westminster Bridge ended in a river wall at the South Bank; `NARROW` in city.py keeps bus shelters, bins, benches and phone boxes off the narrow pavements of small bridges; `shape()` closes slivers of pavement down the middle where a bridge comes ashore; canopy posts no longer stand in front of shop doors (a cafe near Old Street, two shops in Chelsea); the statue in a chicken shop doorway at Canary Wharf moved 4 m.
- **Results** (292 straight lines, 26 December): most go straight across; the rest were looked at one by one. The patches bridgeaudit.py still lists (blocks 2,-2 and -3,-2) are the bridges' own side pavements, ending where grass begins, not islands. What bridgewalk.js still lists is a straight line meeting something real: a bus shelter on Putney Bridge, the ends of the walks on Waterloo and London Bridge running into buildings past the bank, a house corner at the kerb in Kentish Town Road, the mill beside Blaker Road. Both pavement lines on Kentish Town Road stop at that house corner: a player steps round it. bridgecars.js: eleven road bridges, no walls or cars touched, all wheels on tarmac. Paper check: `logs/bridges_after.txt`; what is left there is lamp heads over the road, parked cars and Tower Bridge's own narrower road.
- Known: the off-licence at (-6134, 5001), Battersea side, cannot be entered; the tailor at (-4736, -4598) neither (gap too narrow).
- Unused spare photos (nothing reads them): src_textures/sights/br_bfr2, br_vaux2, br_gros2, br_hung2.
- bridgewalk on the road can now and then stop behind a passing car (Lambeth, 1 run in 4): run that line again before looking for a wall.
- **Flyovers** (`../osm/flyovers.py` = one plan for the whole map, `city_fly.py` draws it; before, each block made its own): ramps start flush with the street and are solid, slip roads join at one height, decks closer than their widths meet in the middle and share one barrier, buildings are cut back (`FL.clear`), lamps and trees under a deck go, no kerb across the foot of a ramp (`FL.FOOT`, added in city_roads.py). Newham Way (block 3,-1) was a 20 m stub because block 3,0 keeps that road level: it is level in both now (`LEVEL`). Checks: `python flyaudit.py` (does each go on in the next block), `flywalk.js` run(from,to) over `cap/flywalk.json` (26 lines, 12.9 km). No traffic runs on the flyovers.
- Flyover results (26 December): all 26 walked end to end; every shop door in the eleven blocks opened (6,401); cars at all 28 ramp ends touch nothing, except once a car at the foot of the Silvertown ramp (5980, 1489), where the road ends (2 runs in 11). `sliveraudit.py` lists 278 thin strips of pavement (.7 to .95 m) between the halves of dual carriageways: none on a bridge, left as central reservations.


## Places (26 December 2026, in the cloud), for "Waterloo is just a big load of garages" and "build what is actually on the maps"

The table of every kind, and how well the game shows it, is `../PLACES.md`.

- **Linux:** the build runs there unchanged. Three blocks at once in 15 GB; about four minutes a block.
- **Big stations** (`city_station.py`, `city_station2.py`; shapes from `../osm/stations.py` -> `stations.json`): Waterloo, Charing Cross, Cannon Street, Fenchurch Street (tracks up on arches: stairs behind the street arch), Euston, Paddington, Liverpool Street, Victoria, Marylebone (level with the street). Outline, platforms, their numbers and the tracks are the map's; `STN_DOORS` says where the street arches are. Waterloo also has a street-level hall with the way down to the Tube. Options there: `stray` (how far a platform end may be out of line), `skip`, `heads`, `reach`, `ext` (short platforms run out to the common line, Euston).
  - Paddington's, Liverpool Street's and part of Victoria's tracks are "covered" or "tunnel" on the map, so `blocks.py` leaves them out; `stations.py` puts them back (`rail`).
  - Tall blocks that stand over a station (Embankment Place, Cannon Place, Victoria Place) are lifted on to its roof (`stn_over`); before, they stood inside it.
  - Liverpool Street's platforms are one floor down in real life; here they are level with the street.
- **Places** (`city_places.py`, `2`, `3`; data from `../osm/places.py` -> `../osm/places/`): each kind is one function, called for everything of that kind in the block. A building that gets a front of its own is given a style (`b['sty'][0]`), which `PLF` (walls) and `PLR` (roof) look up.
- Stadium stands: seats rise with the distance from the pitch (`pl_stand`), so any outline works; where the stands close right round, one or many, a way in is cut on the side nearest a road (`pl_wayin`).
- See-through things (fences, nets) are in a chunk group of their own, `c`, the only city geometry that throws pixels away.
- `js/london.js`: the player is put back on dry land only below -4.05 m, so slipways and piers can be walked on.
- `js/flow.js`, `nets.py`: the flyovers are now part of the road net, with heights; cars on them ignore what is below, and the other way round.
- **Why the flyovers (and Kingsway, London Wall, half of the Westway) had no traffic:** a street counted only if it was 5.15 m wide everywhere, also a one-way one, and one narrow link of 6 m at a junction cut off everything behind it. One-way streets now need 3.4 m, and short one-way links of main roads always count (`city_routes.py`); the fit test in `netready.js` still throws out what a car cannot pass. Where both halves of a road end at a tunnel or the edge of the map, cars turn round there (`nets.py`). Lanes with traffic: 33,234 -> 39,108. Flyovers still without: the A12 at Hackney Wick, the Blackwall Tunnel approach at Greenwich, the slip road at Shepherd's Bush.
- `routes.py`: does the streets-for-traffic step again from the saved plans, for all blocks, in ten seconds. Then `nets.py`, `netready.js`, `net.sh`.
- **Stray strips of pavement** (`city_roads.py`, "stray strips"): short ones under a metre wide, between two bits of road, become road (never take water off the road there: it paves over every bridge in the block; `bridgeaudit.py` shows it at once). `sliveraudit.py`: 62 -> 34, all of them middles of dual carriageways or longer than 25 m.
- `blocks.py`: outlines called "... Tube Station (building and tunnels)" are what is underground, not a building; Victoria's had stood in front of the main entrance.
- **Shops nobody can reach** (`tiles.py`, `reach`): if there is no room to stand at a shop's door, because of a railway arch, a fence or the next house, it stays shut. 41 of 47,743.
- **Billboards:** `bill_sites.py` must run after any rebuild, or old billboards end up across new shop doors.
- Platforms in the street-level stations are .7 m above the hall; there is a step all along their ends (`city_station2.py`).
- A shop front is no longer put on a wall that faces a gap under two metres (the tailor at (-4736, -4598)).
- `blocks.py`: a nameless "station" one floor up is the canopy of a bus station, a roof on posts, not a warehouse (Victoria). Statues now carry their kind: person, bust, cross, obelisk, stone, sculpture.
- **Phones:** `lite_sheets.py` makes the smaller sheets the phone version loads. It must run after any new sheet.
- `bridgeaudit.py` after this round: 77 faults, 6 patches, 22 walls (before: 111, 10, 91).
