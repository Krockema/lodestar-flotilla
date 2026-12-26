# Lodestar Flotilla

A single-player starship strategy game for the browser. Pick a side, explore the
galaxy, run missions, fit out a small flotilla and fight in 3D.

## Sides and endings

| Side | Crew | How to win |
| --- | --- | --- |
| Concord (humans) | Hired at starbases | Break the dreadnought |
| Iskari (living ships) | Grows over time | Bring the seed ship alive to The Cradle |
| Foundry (machines) | Assimilated from enemies | Assimilate 50 crew, then beat the coalition |

## Bases

Clear a raider den or outpost, or take a belt, a colony or a resolved anomaly from
the raiders, and claim it with research data. Three bases at most. Mining bases make
hulls and repairs cheaper, research bases have an extra module slot, colonies give
crew, fortresses quieten the neighbourhood. Attacks are announced days ahead. A base
nobody defends goes dark until you take it back. The later research steps need a
laboratory at a base of your own.

Stations are real targets in battle: a core, a shield generator and modules that can
be shot off. Their layout is the table `STL`, their numbers are `BAL.base`, and
`crownPart()` draws the parts from `models/s_*.json`; `stationPart()` shows simple shapes until those files are loaded.

## Captains

Three captains at most, one per ship, moved between ships at any dock. They are never
bought: raider dens hold one prisoner, some outposts and raider stations do too, and a
starbase offers a rescue contract now and then. If their ship is lost they are wounded
for some days, not dead.

| Captain | Gives | Costs |
|---|---|---|
| Ace | Fly-by and engine burn recharge faster | Weaker shield |
| Gunner | Aims at guns, shields or engines | Steady course first, easier to hit while aiming |
| Engineer | Mends one broken system at a time in a few seconds | The reactor stays on Even |
| Raider | The special works twice | Each use tears off hull |
| Warden | Enemies shoot at this ship, not at its neighbours | Slower |

A general comes aboard with the command ship (Lodestar or Command Cruiser), takes no
captain's place, and gives the whole fleet one order per battle, chosen before it starts:

- Attack, "Breach": when an enemy shield breaks, the fleet does 30% more damage to that ship for 6 seconds, once per enemy. Your own shields recharge at half speed.
- Defence, "Reactor overload": once per ship, a deadly hit or a fast loss of hull does not kill, and half the shield jumps back. That ship cannot fire for 5 seconds and its shield never recharges again.
- Manoeuvre: engine burn and fly-by are ready again twice as fast.

Each side's general is better at one of them. The order ends when the command ship is lost.
Numbers are `BAL.gen`, `s.gen` on the command ship is the order.

Captains' numbers are `BAL.cap`, texts and suitable ships are `CPT`, `s.cpt` on a ship is its captain.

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
- `ships/stations.py`: the stations in the Crown style (prefix `s_`), one file per part: `python3 ships/stations.py models`
- `ships/starbases.py`: the starbases you dock at, two for each side and a free port: `python3 ships/starbases.py models`
- `ships/raiders.py`: the Raider fleet, night hunters (prefix `r_`): `python3 ships/raiders.py models`
- `ships/`: Sculta sources for those models. Prefix `p_` Concord, `r_` Raiders,
  `i_` Iskari, `f_` Foundry
- `tests/`: checks and autopilot balance runs

## Change a ship

The Iskari destroyer and frigate are the exception (needs numpy): `cd ships && python3 i_dst.py`
and `python3 ships/i_frg.py models/i_frg.json`. All other Iskari ships: `python3 ships/iskari.py models/`.
All others come from Sculta:

With [Sculta](https://github.com/wrong-nebula/sculta) installed in some folder:

    SCULTA_DIR=/path/to/that/folder ships/build.sh p_int.s
    cd ships && node tojson.js f_int

## Tests

    npm install && npx playwright install chromium
    npm run check    # script syntax, ship slots and power
    npm start        # in a second terminal
    npm test         # plays all three endings
    npm run test:bot # random clicking
    node tests/bases.js        # claim, defend, lose and retake bases (add `phone` for a small screen)
    node tests/captains-ui.js  # rescue, assign, fight with and lose captains (add `phone`)
    node tests/captains.js all 0 # what each captain is worth on each ship, on autopilot
    node tests/starbases.js    # who has which starbase, and a picture of each (add `phone` for a small screen)
    node tests/orders.js all   # sample battles: the general's three orders against each other and none
    node tests/rest.js         # the resting fleet: no ship touches another or the station (add `phone`)
    node tests/controls.js     # battle controls: always in reach, sound panel, order circle (add `phone 390 844`)
    node tests/tutorial.js     # plays the tutorial on a desktop and a phone screen, and skips it
    node tests/settings.js     # range and reactor settings stay with their ship
    node tests/balance.js      # win rate, losses, length and enemies per campaign stage
    node tests/manoeuvres.js   # do Get behind and Fly-by pay, against no orders at all?
    node tests/broadside.js    # do the long ships fight better side-on than bow on?
    node tests/speed.js        # draw commands per frame, and do old ship models leave the graphics card?
    node tests/upgrades.js 2   # is every ship upgrade worth the same? (2 = levels)
    node tests/campaign.js 0 3 # whole campaigns with a simple bot (0 Concord, 2 Iskari, 3 Foundry). Ends with a money book: income, spending and what held the next ship back
    node tests/forecast.js     # is the win forecast honest?

All balance numbers sit in one table, `BAL`, near the top of the script in `index.html`.
Prices: bare hulls are `cost` in `CL`, guns and gear are `cr` in `MD` times `BAL.gear`.

## Copyright

© 2026 Martin Krockert. All rights reserved. No permission is given to copy,
change, share or sell this game or its parts.

The recordings in `sounds/` are public domain or CC0 (see `sounds/CREDITS.md`).
three.js (MIT) and the web fonts are loaded from their own sources and keep their
own licences.
