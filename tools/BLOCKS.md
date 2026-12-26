# London, block by block

The user, 25 December 2026: "Finish all blocks then after we can go through each block 1 by 1 and add more detail and fix bugs etc". Picture with the numbers: `blocks_map.png`. Each block is about 2 km by 2.2 km. Made by tools/blender/blocks_md.py from the map; the Status column is filled in by hand, so don't run it again.

For each block: 1. look at it from the air and at 12 or more street spots, compare with the real place; 2. list what is wrong (clipping, wrong buildings, bare spots) and what the place is known for; 3. fix and add; 4. rebuild with `blocks_run.sh "i,j"`, `net.sh i,j ...`, `bill_sites.py`; 5. doors, walls, Tube stairs, traffic, sound; 6. note it here.

| No. | Block | Area | Tube stops | Status |
|---|---|---|---|---|
| 1 | -1,0 | South Bank & Waterloo | Lambeth North, Borough, Waterloo, Southwark, Temple, Blackfriars, Mansion House, St. Paul's | built, not gone through |
| 2 | 0,0 | Tower Bridge, London Bridge & Bermondsey | Bank, Cannon Street, Monument, London Bridge, Bermondsey, Tower Hill, Aldgate East, Aldgate | built, not gone through |
| 3 | -1,-1 | Clerkenwell, Holborn & Angel | Holborn, Chancery Lane, Angel, Barbican, Farringdon | built, not gone through |
| 4 | 0,-1 | Shoreditch, Spitalfields & Hoxton | Moorgate, Liverpool Street, London Liverpool Street, Old Street | built, not gone through |
| 5 | -1,1 | Kennington & Elephant | Oval, Kennington, Elephant & Castle | built, not gone through |
| 6 | -2,0 | Westminster, Soho & Mayfair | St. James's Park, Westminster, Bond Street, Green Park, Piccadilly Circus, Oxford Circus, Charing Cross, Embankment, Leicester Square, Covent Garden | gone through 25 Dec: shops where the map has them (82% of 2,530 have a front within 12 m; 4,743 in all, the rest fill shopping streets), Chinatown, theatres, market hall, Cenotaph, Downing Street gates, Seven Dials, three video scenes. 26 Dec: every landmark remade from photos, Westminster Bridge in iron |
| 7 | 0,1 | Old Kent Road & Walworth | - | built, not gone through |
| 8 | 1,0 | Wapping & Rotherhithe | Canada Water | built, not gone through |
| 9 | -2,-1 | King's Cross, Bloomsbury & Fitzrovia | Regent's Park, Goodge Street, Great Portland Street, Warren Street, Euston Square, Russell Square, Mornington Crescent, Euston, King's Cross St Pancras | built, not gone through |
| 10 | 1,-1 | Whitechapel, Bethnal Green & Stepney | Whitechapel, Bethnal Green, Stepney Green | built, not gone through |
| 11 | -2,1 | Victoria, Pimlico & Vauxhall | Battersea Power Station, Pimlico, Victoria, Nine Elms, Vauxhall | built, not gone through |
| 12 | -1,-2 | Islington & Highbury | Caledonian Road, Holloway Road, Highbury & Islington | built, not gone through |
| 13 | 0,-2 | Dalston & De Beauvoir | - | built, not gone through |
| 14 | 1,1 | South Bermondsey & Surrey Quays | - | built, not gone through |
| 15 | -2,-2 | Camden Town & Kentish Town | Camden Town, Kentish Town | built, not gone through |
| 16 | -3,0 | Hyde Park, Knightsbridge & Marble Arch | Lancaster Gate, Knightsbridge, Marble Arch, Paddington, Hyde Park Corner | built, not gone through |
| 17 | -1,2 | Brixton & Stockwell | Brixton | built, not gone through |
| 18 | 0,2 | Camberwell, Peckham & Denmark Hill | - | built, not gone through |
| 19 | 1,-2 | Hackney & Homerton | - | built, not gone through |
| 20 | -3,-1 | Marylebone, Baker Street & Paddington | Paddington (Circle and Hammersmith & City lines), Edgware Road, Marylebone, St. John's Wood, Baker Street | built, not gone through |
| 21 | 2,0 | Canary Wharf & Poplar | Canary Wharf | built, not gone through |
| 22 | 2,-1 | Bow & Mile End | Mile End, Bow Road, Bromley-by-Bow | built, not gone through |
| 23 | -3,1 | Chelsea & Sloane Square | South Kensington, Sloane Square | built, not gone through |
| 24 | -2,2 | Clapham | Clapham Common, Clapham North, Stockwell | built, not gone through |
| 25 | 1,2 | New Cross Gate & Nunhead | - | built, not gone through |
| 26 | 2,1 | Greenwich & Isle of Dogs | - | built, not gone through |
| 27 | -1,-3 | Finsbury Park & Holloway | Arsenal, Finsbury Park, Manor House | built, not gone through |
| 28 | 0,-3 | Stoke Newington & Stamford Hill | - | built, not gone through |
| 29 | -3,-2 | Primrose Hill & Belsize Park | Swiss Cottage, Belsize Park, Chalk Farm | built, not gone through |
| 30 | 2,-2 | Hackney Wick & Olympic Park | - | built, not gone through |
| 31 | -2,-3 | Archway & Tufnell Park | Tufnell Park, Archway | built, not gone through |
| 32 | 1,-3 | Clapton | - | built, not gone through |
| 33 | -3,2 | Battersea & Clapham Junction | - | built, not gone through |
| 34 | -4,0 | Notting Hill, Kensington & Bayswater | High Street Kensington, Holland Park, Notting Hill Gate, Bayswater, Queensway | built, not gone through |
| 35 | -1,3 | Herne Hill & Tulse Hill | - | built, not gone through |
| 36 | -4,-1 | Maida Vale & Little Venice | Westbourne Park, Royal Oak, Warwick Avenue, Queen's Park, Maida Vale, Kilburn Park | built, not gone through |
| 37 | 0,3 | Dulwich | - | built, not gone through |
| 38 | 2,2 | Deptford & Lewisham | - | built, not gone through |
| 39 | 3,0 | North Greenwich, the O2 & Canning Town | North Greenwich, Canning Town | built, not gone through |
| 40 | -4,1 | Earl's Court & South Kensington | Fulham Broadway, West Brompton, West Kensington, Earl's Court, Gloucester Road | built, not gone through |
| 41 | 3,-1 | West Ham & Plaistow | West Ham, Plaistow | built, not gone through |
| 42 | -2,3 | Streatham Hill & Clapham Park | Clapham South | built, not gone through |
| 43 | -3,-3 | Hampstead | Hampstead | built, not gone through |
| 44 | 3,1 | East Greenwich | - | built, not gone through |
| 45 | -4,-2 | Kilburn & West Hampstead | Kilburn, West Hampstead, Finchley Road | built, not gone through |
| 46 | 3,-2 | Stratford | Stratford | built, not gone through |
| 47 | -4,2 | Fulham & Parsons Green | Putney Bridge, Parsons Green | built, not gone through |
| 48 | -3,3 | Balham | Balham | built, not gone through |
| 49 | -5,0 | Shepherd's Bush & White City | Shepherd's Bush Market, Goldhawk Road, White City, Wood Lane, Latimer Road, Kensington (Olympia) | built, not gone through |
| 50 | -5,-1 | Ladbroke Grove & Kensal Green | Ladbroke Grove, Kensal Green | built, not gone through |
| 51 | -5,1 | Hammersmith | Ravenscourt Park, Hammersmith (Circle and Hammersmith & City lines), Barons Court | built, not gone through |
| 52 | -5,2 | Putney | East Putney | built, not gone through |

## What block 6 taught (use it for every later block)
- The shop rule in `tools/blender/city_fronts.py` runs for any block when it is rebuilt: real shops on their real walls, squares, parks and streets without cars count as fronts. So rebuilding a block fixes its missing shopfronts first; look at it only after that.
- West End extras are only for -2,0: `west_plan.py`, `textures_west.py`, `shot_w.py` (SHIP=1), `west_scenes.json` -> `js/data/scenes.js`, `js/scenes.js`. Copy the pattern for the next block's own sights.
- After a rebuild: `nets.py` + `netready.js` if anything new stands in a road, `net.sh i,j`, `bill_sites.py`, `tubereach.py`, then in the game `blockdoors.js` run('B', x0, z0, x1, z1) (every shop door, 2 to 3 minutes for the busiest block).
- New picture sheets always go LAST in the order in city.py.
- Before using the shop rule again, count the filler: rooms with no mapped shop within 50 m were 189 of 4,743 in block 6.
- Known and left in block 6: a bus turning near (-3829, -509) cuts about .7 m into a wall, roughly once a minute; a lamp post stands on the join at (-3477, -1077).
- Look from the road: stand on a traffic lane (`__W.life.traffic.flow.lanes`), not at guessed coordinates, or the camera ends up indoors. The game pauses itself when it loses the mouse: check `#paused` before believing a test.
