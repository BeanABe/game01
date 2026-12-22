# Peaceful House Defense

A gentle 2.5D house-defense game for kids and families. Bean and Be guard their yard against seven kinds of naughty visitors, from fence-bumping dogs to coin-stealing thieves and floating aliens. Nobody gets hurt: a soaked visitor pops into a puff of white smoke and drops coins.

## Play

You need [Node.js](https://nodejs.org) 22.12 or newer.

```bash
npm install
npm run dev
```

Open the address it prints. To play on a tablet, connect it to the same Wi-Fi, run `npm run dev -- --host`, and open the "Network" address on the tablet.

Pick a kid, dress both kids (five outfits each), then choose Easy or Challenge.

| | Easy | Challenge |
|---|---|---|
| Move | Arrow keys, WASD, or drag anywhere | Arrow keys, WASD, or drag on the left half |
| Shoot | Automatic | Hold the mouse button, drag on the right half, or hold Space to aim at the nearest visitor |
| Change weapon | Keys 1 to 7, or tap the bar at the bottom | Same |
| Upgrades | Cheaper, plus one free pick after a wave | Bought with coins |

The yellow Upgrades button works at any time, also in the middle of a wave. It improves the weapon in hand, the house and its fence, two garden lamps, a sprinkler, an arrow tower and a smoke cannon. New weapons drop from visitors; walk over them to add them to the bar. The weapon in your hand changes only when you change it.

Esc pauses the game. The kid you don't pick guards the yard alone: chasing thieves, picking a fitting weapon, collecting coins and handing over milk.

A big boss closes every wave: Jelly King, Trash Muncher, Grumpy Pumpkin, Mother Ship and Mega Cat Robot. Red marks on the grass show where the next move will land.

## Change the game

- `src/config/tuning.ts` has the hearts, speeds, weapons, visitors, waves and prices.
- `src/config/text.ts` has all the on-screen words.
- `src/logic/` holds the rules and never touches graphics, so tests can play whole games in milliseconds.
- `src/entities/`, `src/scenes/` and `src/input/` draw the game and read the controls.

## Test

```bash
npm test            # rules and balance
npm run playtest    # plays full games in Google Chrome with keys, mouse and touch
npm run build       # type-check, then build into dist/
```

`tools/cut_assets.py` and `tools/cut_kids.py` cut most pictures in `public/assets/` out of the original artwork, which is not in this repository. The bosses are drawn in `tools/bosses/`; after changing one, run `node tools/render_bosses.mjs`.

## Credits

Game and artwork: Vu Le Minh. Built with [Phaser](https://phaser.io) (MIT) and the [Fredoka](https://fonts.google.com/specimen/Fredoka) font (OFL 1.1).
