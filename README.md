# Peaceful House Defense

A gentle 2.5D house-defense game for kids and families. Bean and Be guard their yard with a water blaster while naughty dogs bump the gate and sneaky cats hop the fence to steal coins. Nobody gets hurt: a soaked visitor pops into a puff of white smoke and drops coins.

## Play

You need [Node.js](https://nodejs.org) 22.12 or newer.

```bash
npm install
npm run dev
```

Open the address it prints. To play on a tablet, connect it to the same Wi-Fi, run `npm run dev -- --host`, and open the "Network" address on the tablet.

| | Easy | Challenge |
|---|---|---|
| Move | Arrow keys, WASD, or drag anywhere | Arrow keys, WASD, or drag on the left half |
| Shoot | Automatic | Hold the mouse button, drag on the right half, or hold Space to aim at the nearest visitor |
| Upgrades | One free pick after a wave | Bought with coins |

Esc pauses the game. The kid you don't pick follows along, shoots, collects coins and hands over milk.

## Change the game

- `src/config/tuning.ts` has the hearts, speeds, waves and prices.
- `src/config/text.ts` has all the on-screen words.
- `src/logic/` holds the rules and never touches graphics, so tests can play whole games in milliseconds.
- `src/entities/`, `src/scenes/` and `src/input/` draw the game and read the controls.

## Test

```bash
npm test            # rules and balance
npm run playtest    # plays full games in Google Chrome with keys, mouse and touch
npm run build       # type-check, then build into dist/
```

`tools/cut_assets.py` cuts the pictures in `public/assets/` out of the original artwork. That artwork is not in this repository.

## Credits

Game and artwork: Vu Le Minh. Built with [Phaser](https://phaser.io) (MIT) and the [Fredoka](https://fonts.google.com/specimen/Fredoka) font (OFL 1.1).
