# Peaceful House Defense

A gentle 2.5D house-defense game for kids and families. Bean and Be guard their yard against naughty visitors, from fence-bumping dogs to coin-stealing thieves and floating aliens. Nobody gets hurt: a soaked visitor pops into a puff of white smoke and drops coins.

## Play

You need [Node.js](https://nodejs.org) 22.12 or newer.

```bash
npm install
npm run dev
```

Open the address it prints. To play on a tablet, connect it to the same Wi-Fi, run `npm run dev -- --host`, and open the "Network" address on the tablet.

Pick a kid, dress both kids, choose a place, then choose Easy or Challenge. Each of the ten outfits has a small perk, such as running faster or one more heart.

| | Easy | Challenge |
|---|---|---|
| Move | Arrow keys, WASD, or drag anywhere | Arrow keys, WASD, or drag on the left half |
| Shoot | Automatic | Hold the mouse button, drag on the right half, or hold F to aim at the nearest visitor |
| Change weapon | Keys 1 to 7, or tap the bar at the bottom | Same |
| Special move | Key E, or tap the round button when it is full | Same |
| Call Dad or Mom | Key Q or R, or tap a face when the pink ring is full | Same |
| Upgrades | Cheaper, plus one free pick after a wave | Bought with coins |

Space or the yellow Upgrades button opens the upgrades at any time, also in the middle of a wave. It improves the weapon in hand, the house and its fence, two garden lamps, a sprinkler, an arrow tower and a smoke cannon. New weapons drop from visitors; walk over them to add them to the bar. The weapon in your hand changes only when you change it. The second level of a lamp, sprinkler, tower or cannon asks you to pick one of two directions.

Helpers can stand anywhere on the grass. Press M, or tap Move helpers in the upgrades, and drag them; a ring shows how far each one reaches. The game waits meanwhile.

Esc pauses the game. The kid you don't pick guards the yard alone: chasing thieves, picking a fitting weapon, collecting coins and handing over milk.

A big boss closes every wave: Jelly King, Trash Muncher, Grumpy Pumpkin, Mother Ship and Mega Cat Robot. Red marks on the grass show where the next move will land.

Snowy Day has visitors of its own: Frosty Slime, Snowball Imp, Arctic Fox, Penguin Bandit, Frost Spirit and Polar Bear. The imp stops at the fence and throws snowballs at the kids, so step off the red mark. The bosses there are Frost King, Grumpy Snowman, Baby Yeti, Icicle Golem and Snow Blower Bot.

Bean's special move drops water balloons on visitors, and Be's puts them in bubbles. When the two kids stand close together, both moves happen at once and the fence is mended.

## Mom and Dad

Popping visitors slowly fills the pink family meter, and it fills faster when the fence loses hearts. When it is full, call Dad or Mom. They drop into the yard as big as a boss, say a few kind words and help for about seven seconds, running from visitor to visitor and jumping over the fence. Their outfit is a surprise:

| | Weapon | What it does to visitors |
|---|---|---|
| Dad | Badminton racket | Spins them; small ones fly over the fence |
| Dad | Samurai sword | Petals swirl around them and they stop |
| Dad | Laser flashlight | The beam goes through everyone in line, shrinks them and slows them |
| Mom | Frying pan | Bong! Flat as a pancake |
| Mom | Fire staff | They hop around with a hot seat |
| Mom | Ice staff | Frozen in a block of ice |

## Stars

A wave gives up to three stars: one for finishing it, one for a strong fence and one for using the special move. The game keeps the best result of every wave on the device. Stars open new places (5 for Rainy Day, 12 for Snowy Day, 20 for School Yard, 30 for Evening Park) and decorations for the yard: a koi pond, a stone lantern, a fox shrine, a dog house and a rocket. The cherry tree is there from the start, and on a snowy day all of them are covered in snow. The Sticker Book on the first screen shows everyone met so far, on one page for the garden and one for the snow. After waves 2 and 4 there is a ten-second bonus round.

To open everything at once, add `?unlock=all` to the address.

The note button mutes all sound. Music and voices have their own switches on the pause screen.

## Change the game

- `src/config/tuning.ts` has the hearts, speeds, weapons, visitors, waves and prices.
- `src/config/text.ts` has all the on-screen words.
- `src/audio/` makes the sound effects and music while the game runs. The tunes are written as notes in `music.ts`.
- `tools/voices/` has the short Japanese shouts of the family. To use your own recordings, replace the mp3 files and run `npm run pack-voices`.
- `src/logic/` holds the rules and never touches graphics, so tests can play whole games in milliseconds.
- `src/entities/`, `src/scenes/` and `src/input/` draw the game and read the controls.

## Test

```bash
npm test            # rules and balance
npm run playtest    # plays full games in Google Chrome with keys, mouse and touch
npm run build       # type-check, then build into dist/
```

`tools/cut_assets.py`, `tools/cut_kids.py` and `tools/cut_parents.py` cut most pictures in `public/assets/` out of the original artwork, which is not in this repository. `tools/cut_snow.py` cleans the snow visitors, the pond, the lantern, the shrine and the cherry tree. The other bosses, the school, the ice-cream shop, the dog house and the rocket are drawn in `tools/drawings/`; after changing one, run `node tools/render_drawings.mjs`.

## Credits

Game and artwork: Vu Le Minh. Built with [Phaser](https://phaser.io) (MIT) and the [Fredoka](https://fonts.google.com/specimen/Fredoka) font (OFL 1.1).

Voices: VOICEVOX:白上虎太郎 (Bean), VOICEVOX:小夜 (Be), VOICEVOX:玄野武宏 (Dad) and VOICEVOX:もち子(cv 明日葉よもぎ) (Mom), made with [VOICEVOX](https://voicevox.hiroshiba.jp). Anyone who reuses the clips must keep this credit and follow the terms of VOICEVOX and of each character.
