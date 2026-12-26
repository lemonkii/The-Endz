# Building London without the PC

This branch (`build-tools`) is the live game plus the tools and map data that build it. The live site is made from `main`: nothing here is live until it is merged there.

First time: `pip install numpy shapely opencv-python-headless pillow scipy`, then `python tools/pack.py unpack` (3 GB on disk, a few seconds). Read `tools/HANDOVER.md` (what the user asked for, in their words), then `tools/blender/PROGRESS.md`.

Changing the map, from `tools/blender`:
1. Edit the plan: `city*.py` (streets, buildings, stations), `../osm/bridges.py`, `../osm/flyovers.py`. Map data for a block is in `../osm/blocks/D_<i>_<j>.json`.
2. `bash blocks_run.sh "<i,j> <i,j>" <how many at once> 600` : one to three minutes a block, about 3 GB of memory each.
3. `bash net.sh <i,j> <i,j>` packs the changed blocks into `assets/london`.
   After blocks were rebuilt, run `python bill_sites.py` (billboards) as well. If only the rule for which streets carry traffic changed, `python routes.py` does that part for every block without a rebuild.
   When a new sheet of textures was added, or a new kind of thing uses an old one, run `python lite_sheets.py` afterwards: it makes the smaller sheets for phones.
4. Checks on paper: `bridgeaudit.py`, `flyaudit.py`, `sliveraudit.py`, `tubereach.py`. In the game: serve the repository root over http and use `blockdoors.js`, `bridgewalk.js`, `flywalk.js`.

Commit the changed `assets/` and `tools/` source files. `python tools/pack.py pack tools` squeezes the big files again after a build.

Works on Linux as it is (Python 3.13, 4 cores, 15 GB: three blocks at once, about an hour for all 52).

Where places come from: `../osm/blocks.py` (raw data to a block's plan), `../osm/places.py` (pitches, playgrounds, piers, churches, theatres and so on, written to `osm/places/`), `../osm/stations.py` (outline, platforms and tracks of the big stations, written to `osm/stations.json`). The builders are `city_station*.py` and `city_places*.py`; where a station's doors are is `STN_DOORS` in `city_station.py`. After changing `blocks.py`, `places.py` or `stations.py`, run it once, then rebuild the blocks. `PLACES.md` says which kinds are done.

What the map says stands somewhere: `python tools/osm/placecount.py <x> <z> <metres>` (x east, z south, metres from London Bridge).

Not here: Blender models and textures in the making (`lm.sh` and the `textures_*.py` scripts need photos and Blender from the PC). The finished textures and models are in `assets/`. Rules for looks, names, logos and personal details are in HANDOVER.md.
