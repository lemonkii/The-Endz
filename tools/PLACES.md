# What the map data holds, and what the game does with it

Counts are from `python tools/osm/placecount.py` and `python tools/osm/places.py`, for the whole map (52 blocks). Each kind is made once, in code, and put wherever the data has one. The builders are `tools/blender/city_places.py`, `city_places2.py`, `city_places3.py` (places) and `city_station.py`, `city_station2.py` (big stations).

"Looked at" means seen in a screenshot of the running game, not every one of them.

## Shown properly

| Kind | How many | What you get |
|---|---|---|
| Big railway stations | 10 | Waterloo, London Bridge, Charing Cross, Cannon Street, Fenchurch Street, Euston, Paddington, Liverpool Street, Victoria, Marylebone: front, clock, concourse to walk into, boards, gates, platforms, trains. |
| Tube stations | 260 station points, 423 entrances | entrances with stairs down, ticket hall, trains |
| Shops, pubs, cafes, restaurants, takeaways, chemists | about 15,000 | a front with an invented name; most can be entered |
| Boathouses | 27 | open doors, racks of boats |
| Slipways | 8 | a ramp you can walk down to the water |
| Piers and landing stages | 463 | gangway and deck; the big ones have a waiting room and a name arch |
| Houseboats | 136 | on the water, lit |
| Sports pitches | 2,674 | right markings, goals, nets, hoops or stumps for football, rugby, cricket, tennis, netball, basketball, hockey, bowls, table tennis, skate |
| Running tracks | 24 | lanes and lines |
| Playgrounds | 1,500 | swings, slide, roundabout, seesaw, climbing frame, springers on soft ground, fenced |
| Bandstands | 21 | raised, railed, lit, pointed roof |
| Stadiums | 10 of 13 | stands with a crowd facing the pitch, hoardings, roof and lights. The O2, the Aquatics Centre and the VeloPark are not bowls and are left as they were |
| Gasholders | 14 | iron frame |
| Churches | 997 | long roof, tower or spire, stained glass |
| Burial grounds | 57 | rows of leaning stones |
| Fountains | 300 | basin and column |
| Theatres, cinemas, concert halls, arts centres | about 330 | canopy with bulbs, poster cases, foyer doors, a board on the cinemas |
| Museums, galleries, courts | about 190 | hanging banners, and columns with a pediment where there is room |
| Libraries, police and fire stations | about 120 | book windows, blue lamp, red engine doors |
| Statues, busts | about 330 | a bronze figure on a plinth |
| War memorials, obelisks, inscribed stones | about 220 | cross, obelisk or stone |
| Modern sculpture | about 400 | one of five made-up shapes, not the real work |
| Mosques | 57 of the 116 buildings of other faiths | domes and a minaret |
| Small station buildings | 238 | arched windows, canopy, clock; you cannot go inside (the Tube entrances beside them do work) |
| Factory chimneys, storage tanks, park shelters | 40, 44, 70 | brick stack, steel tank with ladder, open shelter with a bench |
| Trees, benches, bins, post boxes, phone boxes, bus stops, signals, crossings, lamps | tens of thousands | at their mapped spots |
| Big sights | 20 or so | made one by one, see PROGRESS.md |

## Shown, but wrong or only roughly

| Kind | How many | What is wrong |
|---|---|---|
| Schools, hospitals, universities | about 1,900 buildings | the right shape and height, but look like any other block; no gates, signs or ambulance bays |
| Temples, gurdwaras, synagogues | the other 59 | a small tower, eaves or a gable on the roof, but the walls are the same stone front as any big building; those without a building of their own on the map are not marked at all |
| King's Cross, St Pancras | 2 | made with the big sights: right from outside, but you cannot walk in |
| Blackfriars, Finsbury Park | 2 | tracks and platforms under a plain roof |
| Car parks | 5,100 | plain tarmac, some parked cars, no bays or ticket machines |
| Gardens and squares | 12,400 | grass and trees; no flower beds |
| Market places | 80 | Covent Garden and Borough are made; the rest are open paving |
| Bus stations | 7 | a roof on posts, no stands |
| Electricity substations, toilets, greenhouses | about 1,200 | all the same small brick hut |
| Walls and fences | about 750 mapped | only those round pitches, playgrounds and rail lines |

## Not shown at all

| Kind | How many |
|---|---|
| Plaques (blue ones included) | about 1,400 |
| Murals, mosaics, street art | about 170 |
| Historic ships | 13 (HMS Belfast is a sight) |
| Marinas as places (their pontoons are there) | 15 |
| Windmills, helipads, lighthouse, lock gates | 1 or 2 of each |
| Castles and ruins other than the Tower | about 12 |
| Outdoor pools | 3 |

## What to do next, in this order

1. Schools and hospitals: gate, sign and railings.
2. Market stalls on the 80 market places.
3. Bays and machines in the bigger car parks.
4. Insides for King's Cross and St Pancras.
