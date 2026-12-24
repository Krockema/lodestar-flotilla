# Lodestar Flotilla

A single-player starship strategy game for the browser. Pick a side, explore the
galaxy, run missions, fit out a small flotilla and fight in 3D.

## Sides and endings

| Side | Crew | How to win |
| --- | --- | --- |
| Concord (humans) | Hired at starbases | Break the dreadnought |
| Iskari (living ships) | Grows over time | Bring the seed ship alive to The Cradle |
| Foundry (machines) | Assimilated from enemies | Assimilate 50 crew, then beat the coalition |

## Run it

The game needs a web server, because it loads the ship models as files:

    npm start        # then open http://localhost:8765

It loads three.js r128 and its fonts from the web, so it needs an internet
connection. Progress is saved in the browser.

## What is where

- `index.html`: the whole game (markup, styles, script)
- `models/`: ship models the game loads (glTF as JSON)
- `sounds/`: the effects pack, how it is mixed, and where every recording comes from
- `ships/foundry/`: the Foundry fleet (prefix `f_`), generated with Python and numpy:
  `python3 ships/foundry/fleet.py models`
- `ships/`: Sculta sources for those models. Prefix `p_` Concord, `r_` Raiders,
  `i_` Iskari, `f_` Foundry
- `tests/`: checks and autopilot balance runs

## Change a ship

The Iskari destroyer and frigate are the exception (needs numpy): `cd ships && python3 i_dst.py`
and `python3 ships/i_frg.py models/i_frg.json`. All other Iskari ships: `python3 ships/iskari.py models/`.
All others come from Sculta:

With [Sculta](https://github.com/wrong-nebula/sculta) installed in some folder:

    SCULTA_DIR=/path/to/that/folder ships/build.sh i_int.s
    cd ships && node tojson.js f_int

## Tests

    npm install && npx playwright install chromium
    npm run check    # script syntax, ship slots and power
    npm start        # in a second terminal
    npm test         # plays all three endings
    npm run test:bot # random clicking
    node tests/balance-campaign.js
    node tests/balance-finals.js

## Copyright

© 2026 Martin Krockert. All rights reserved. No permission is given to copy,
change, share or sell this game or its parts.

The recordings in `sounds/` are public domain or CC0 (see `sounds/CREDITS.md`).
three.js (MIT) and the web fonts are loaded from their own sources and keep their
own licences.
