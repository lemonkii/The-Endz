# Building London without the PC

This branch (`build-tools`) is the live game plus the tools and map data that build it. The live site is made from `main`: nothing here is live until it is merged there.

First time: `pip install numpy shapely opencv-python-headless pillow scipy`, then `python tools/pack.py unpack` (3 GB on disk, a few seconds). Read `tools/HANDOVER.md` (what the user asked for, in their words), then `tools/blender/PROGRESS.md`.

Changing the map, from `tools/blender`:
1. Edit the plan: `city*.py` (streets, buildings, stations), `../osm/bridges.py`, `../osm/flyovers.py`. Map data for a block is in `../osm/blocks/D_<i>_<j>.json`.
2. `bash blocks_run.sh "<i,j> <i,j>" <how many at once> 600` : one to three minutes a block, about 3 GB of memory each.
3. `bash net.sh <i,j> <i,j>` packs the changed blocks into `assets/london`.
4. Checks on paper: `bridgeaudit.py`, `flyaudit.py`, `sliveraudit.py`, `tubereach.py`. In the game: serve the repository root over http and use `blockdoors.js`, `bridgewalk.js`, `flywalk.js`.

Commit the changed `assets/` and `tools/` source files. `python tools/pack.py pack tools` squeezes the big files again after a build.

What the map says stands somewhere: `python tools/osm/placecount.py <x> <z> <metres>` (x east, z south, metres from London Bridge).

Not here: Blender models and textures in the making (`lm.sh` and the `textures_*.py` scripts need photos and Blender from the PC). The finished textures and models are in `assets/`. Rules for looks, names, logos and personal details are in HANDOVER.md.
