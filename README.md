# Peaceful House Defense

A gentle 3D house-defense game for kids and families. Bean and Be guard their yard against naughty visitors, from fence-bumping dogs to coin-stealing thieves and floating aliens. Nobody gets hurt: a soaked visitor pops into a puff of white smoke and drops coins.

## Play

You need [Node.js](https://nodejs.org) 22.12 or newer.

```bash
npm install
npm run dev
```

Open the address it prints. To play on a tablet, connect it to the same Wi-Fi, run `npm run dev -- --host`, and open the "Network" address on the tablet.

Browsers keep a page silent until the first tap, so the game opens with "Click or tap to start"; then the music begins. The first page shows the family house in 3D, with Bean and Be in front of it, Mom and Dad in the garden and visitors strolling by. After the first tap on the page, each kid says hello in Japanese the first time the mouse is over them. Pick a kid, dress both kids, then choose a place. Each of the ten outfits has a small perk, such as running faster or one more heart. The Credits button in the corner lists the voices, fonts and libraries the game uses.

| | Keyboard and mouse | Tablet or phone |
|---|---|---|
| Move | Arrow keys or WASD | The joystick; it comes to your thumb anywhere on the left half |
| Shoot | Hold the mouse button to aim, or hold F to aim at the nearest visitor | Hold the big round button to shoot at the nearest visitor, push it to one side to aim |
| Change weapon | Keys 1 to 7, or click the bar at the bottom | Tap the bar at the bottom |
| Special move | Key E, or click the round button when it is full | Tap the round button when it is full |
| Call a grown-up | Key Q or R when the pink ring is full | Tap a face when the pink ring is full |

### Full screen

The game fills a screen of any shape: a wider or taller one shows more of the lawn. The button with four corners hides the browser's bars. It is at the top right of the first screen and of the game itself, and also on the pause screen.

On an iPad or iPhone the best way is the Home Screen. Open the game in Safari, tap Share, then Add to Home Screen. Started from that icon, the game has no browser bars, and a swipe does not leave full screen.

Space or the yellow Upgrades button opens the upgrades at any time, also in the middle of a wave. Coins pay for a better weapon, a stronger house and fence, two garden lamps, a sprinkler, an arrow tower and a smoke cannon. Everything looks different after an upgrade: the wooden fence becomes a stone wall and then steel plates, and the house ends up as a fortress. New weapons drop from visitors; walk over them to add them to the bar. The weapon in your hand changes only when you change it, and each one is good at something else (see [Weapons and visitors](#weapons-and-visitors)). The second level of a lamp, sprinkler, tower or cannon asks you to pick one of two directions.

Helpers can stand anywhere on the grass. Press M, or tap Move helpers in the upgrades, and drag them; a ring shows how far each one reaches. The game waits meanwhile.

Esc pauses the game. The kid you don't pick guards the yard alone: chasing thieves, picking a fitting weapon, collecting coins and handing over milk.

A big boss closes every wave, and each of the six places has five bosses of its own:

| Place | Bosses, from the first wave to the last |
|---|---|
| Home Garden | Jelly King, Trash Muncher, Grumpy Pumpkin, Mother Ship, Mega Cat Robot |
| Rainy Day | Tipsy Tokkuri, Tummy Tanuki, Yuki-onna, Kappa Chief, Aqua-Doragon |
| Snowy Day | Frost King, Grumpy Snowman, Baby Yeti, Icicle Golem, Snow Blower Bot |
| School Yard | Daruma Roller, Mount Fuji, Komainu, Shisa Lion, School Bell Robot |
| Sweet Shop | Takoyaki King, Big Onigiri, Taiyaki Fish, Ramen Bowl, Cake King |
| Evening Park | Red Oni, Tengu, Nekomata, Nine-Tailed Fox, Blue Lantern Ghost |

The grass shows where the next move will land. A red ring fills up until something falls into it or a boss stamps its foot, and arrows run along the way of a charge. Afterwards the lawn keeps the traces for a moment: a furrow, a crack, or a splat of whatever was thrown. All of this stays inside the fence. The kids' own weapons leave marks too, small and faint ones: puddles from the water blaster and red stains from tomatoes.

The camera goes close when a boss arrives and when it is beaten. The way it arrives depends on the place: out of the ground in the garden, out of a puddle in the rain, from the sky in the snow, in a whirl of leaves at school, with a pop at the Sweet Shop and in blue fire in the park. The Mother Ship lands in rings of light. Bosses also have rings of their own, such as wind for Tengu, snowflakes for Yuki-onna and fish cakes for the Ramen Bowl, and a beaten boss falls apart into what it is made of.

The light changes from wave to wave, from morning to night, when windows and lanterns start to glow.

Snowy Day has visitors of its own: Frosty Slime, Snowball Imp, Arctic Fox, Penguin Bandit, Frost Spirit and Polar Bear. The imp stays outside the fence and throws snowballs at the kids, so step off the red ring.

The Rainy Day belongs to water spirits, many of them from Japanese folk tales: a kappa that sneaks in to steal, a one-eyed umbrella that hops over the fence, a toad that throws water balls, a crab in a straw hat, a big catfish that takes many hits, and five more.

In the School Yard the school things have come alive: pencils, erasers, scissors, a paint tube that throws paint, and a walking chalkboard. The Sweet Shop is full of naughty sweets, from gummy bears to a cupcake that throws cream.

The School Yard also has a three-storey school in place of the house. Its wall starts as stone with a green railing, gets colourful pennants, and ends in blue steel with glowing lamps.

In the Evening Park the old things of a summer festival wake up: a giggling paper lantern, sandals that clip-clop along by themselves, a wall that walks and takes many hits, a bean washer that throws beans, a runaway food cart, and five more.

The yard goes with the seasons. The cherry tree in the Home Garden is in full bloom, and its petals drift over the grass. The Evening Park is in autumn, with a red and yellow maple tree, piles of leaves and more leaves in the wind. In the School Yard two golden ginkgo trees stand next to a maple.

Bean's special move drops water balloons on visitors, and Be's puts them in bubbles. When the two kids stand close together, both moves happen at once and the fence is mended.

## Weapons and visitors

The right weapon hits one and a half times as hard, the wrong one half as hard.

| Weapon | Great against | Weak against |
|---|---|---|
| Water Blaster | works the same on everybody | |
| Tomato | little groups and throwers, who cannot throw for 3 seconds | jumpers |
| Baseball Bat | anyone inside the yard; sends jumpers and thieves flying back over the fence | anyone outside, flyers, giants |
| Marble Blaster | little groups and jumpers | giants |
| Plunger Bow | flyers and throwers; reaches furthest | anyone close by: the arrow bounces off |
| Bubble Blaster | holds jumpers and thieves in the air for a moment, slows down the others | |
| Giant Radish | giants, and thieves inside the yard | flyers, and anyone but giants and jumpers outside |

Visitors come in seven groups, and every place has its own:

| Group | What they do | In the Home Garden |
|---|---|---|
| Giants | Slow, take very many hits, bump the fence now and then | Big Guy |
| Jumpers | Leap over the fence and pounce on the kids. They crouch first: step aside | Sneaky Cat |
| Rammers | Bump the fence, two hearts at a time | Naughty Dog, Dizzy Man |
| Thieves | Climb in and steal coins | Coin Thief |
| Flyers | Hover over the yard and send slowing rings | Little Alien |
| Throwers | Stay outside the fence and throw at a red mark | nobody; they come to the other places |
| Swarms | Three small ones at a time, one hit is often enough | Sleepy Zombie |

When another weapon would work better on the nearest visitor, it glows in the bar with an arrow above it. Big golden stars mean the weapon was right, a small grey puff means it was not. The card at the start of a wave and the Sticker Book show the fitting weapon next to each visitor.

## Mom and Dad

Popping visitors slowly fills the pink family meter, and it fills faster when the fence loses hearts. When it is full, call Dad or Mom. They drop into the yard as big as a boss, shout at the visitors in an angry voice, tell the kids to be brave, and help for about seven seconds, running from visitor to visitor and jumping over the fence. Their outfit is a surprise:

| | Weapon | What it does to visitors |
|---|---|---|
| Dad | Badminton racket | Spins them; small ones fly over the fence |
| Dad | Samurai sword | Petals swirl around them and they stop |
| Dad | Laser flashlight | The beam goes through everyone in line, shrinks them and slows them |
| Mom | Frying pan | Bong! Flat as a pancake |
| Mom | Fire staff | They hop around with a hot seat |
| Mom | Ice staff | Frozen in a block of ice |

In the School Yard two teachers come instead, and call the kids their students:

| | Weapon | What it does to visitors |
|---|---|---|
| Teacher with a whistle | Baseball bat | A home run: small ones fly far away |
| Teacher with a whistle | Water gun | A long stream that soaks and slows them |
| Teacher with a chalk pouch | Wooden ruler | They stand still, then bow and go home |
| Teacher with a chalk pouch | Chalk | Bounces from one visitor to the next in a cloud of dust |

## Stars

A wave gives up to three stars: one for finishing it, one for a strong fence and one for using the special move. The game keeps the best result of every wave on the device. Stars open new places (5 for Rainy Day, 12 for Snowy Day, 20 for School Yard, 25 for Sweet Shop, 30 for Evening Park) and decorations for the yard: a koi pond, a stone lantern, a fox shrine, a dog house and a rocket. The tree is there from the start, and on a snowy day all of them are covered in snow. The Sticker Book on the first screen shows everyone met so far, with a page for each of the six places. After waves 2 and 4 there is a ten-second bonus round.

## Reward cards

After the last wave of a place there is a present with a card in it. Tap the card to turn it over. It moves aside for a page in English and Japanese that tells who the mascot is and which part of Japan it comes from. Every mascot moves in its own way: Daru-Kun tips over and pops up again, Shika-Ru bows, Pud-Din wiggles. Tap a mascot to make it jump out of its card, or drag the card to look at it from all sides.

There are 20 mascots, each on a common, a rare and a legendary card. Of a hundred presents about 60 hold a common card, 30 a rare one and 10 a legendary one, and playing again brings another card. The Cards pages of the Sticker Book keep them all and count the doubles.

To add a mascot:

1. Draw its three cards with the same frames as the others and name them `<number>_<name>_common.png`, `<number>_<name>_rare.png` and `<number>_<name>_legendary.png`.
2. Add its name, region and texts to `src/config/mascots.json`, and its movement to `src/three/mascots.ts`.
3. Build the models and the small pictures:

```bash
python art3d/scripts/card_art.py <folder with the drawings>
blender -b --python art3d/scripts/build.py -- card-<name>-common card-<name>-rare card-<name>-legendary
blender -b --python art3d/scripts/card_pictures.py -- <any folder> card-<name>-common card-<name>-rare card-<name>-legendary
```

4. List the new models in `art3d/catalog.json` and run `npm run pack-models`.
5. If the Japanese text has new letters, run `python tools/pack_font.py`; the game carries only the letters it needs.

The odds are `CARD_ODDS` in `src/config/tuning.ts`.

To open everything at once, add `?unlock=all` to the address.

The note button mutes all sound. Music and voices have their own switches on the pause screen.

## Change the game

- `src/config/tuning.ts` has the hearts, speeds, weapons, visitors, waves and prices. A new visitor names its group in `ENEMIES` and only what is special about it.
- `src/logic/fit.ts` says which weapon fits which group.
- `src/config/text.ts` has all the on-screen words.
- `src/audio/` makes the sound effects and music while the game runs. The tunes are written as notes in `music.ts`.
- `tools/voices/` has the short Japanese shouts of the family and the teachers. To use your own recordings, replace the mp3 files and run `npm run pack-voices`. `tools/make_voices.py` makes new ones with VOICEVOX.
- `tools/draw_title.mjs` draws the Japanese name of the game, `public/assets/title.webp`.
- `src/logic/` holds the rules and never touches graphics, so tests can play whole games in milliseconds.
- `src/three/` shows the 3D models. `src/entities/`, `src/scenes/` and `src/input/` draw everything else and read the controls.
- `src/config/models.ts` says which model stands for what.
- `src/three/HomeYard.ts` is the garden behind the first page, `src/three/daylight.ts` the light from morning to night.
- `src/view.ts` fits the game to the screen.

## Test

```bash
npm test            # rules and balance
npm run playtest    # plays full games in Google Chrome with keys, mouse and touch, on screens of five shapes
npm run build       # type-check, then build into dist/
```

## Models and pictures

Python scripts in `art3d/scripts/` build all characters, visitors, weapons and buildings in Blender 5.3. The built files are not in this repository because they are large; the game has small copies in `public/assets/models/`. After changing a script:

```bash
blender -b --python art3d/scripts/build.py -- house bean-1   # build these two, or all without names
npm run pack-models -- house bean-1                          # make the small copies for the game
npm run draw-pictures -- house bean-1                        # redraw their menu pictures, or all without names
```

The rings, arrows, furrows and splats on the grass are drawings on a magenta background. `python art3d/scripts/effect_pictures.py <folder with the drawings>` cuts them out and puts small copies into `public/assets/effects/`. Names of pictures after the folder make only those.

The road to the gate is one picture for each place, seen from where the camera of the game stands. `blender -b --python art3d/scripts/road.py -- garden snow` renders these two into `public/assets/roads/`, or all six without names. With `-- title` it renders the gravel of the first page from above; the stones there are the models `path-slab-1` to `path-slab-3` and `path-row`. With `-- show` it saves a piece of every road side by side in `art3d/blend/showcase/roads.blend`.

All people, visitors, weapons, buildings and plants have a softer, finer second version, `<name>-ver02`, and these are the ones in the game. The scripts that end in `_ver02.py` build them. The first version still has to be there, because `pack-models` takes the shine of the surface from it. After changing one of them:

```bash
blender -b --python art3d/scripts/things_ver02.py -- house   # build it; people, weapons and visitors have scripts of their own
SEEN=1 node tools/light_models.mjs 90000 art3d/glb/buildings/house-ver02.glb   # a copy with fewer triangles
npm run pack-models -- house
npm run draw-pictures -- house
```

`SEEN=1` is only for buildings and other things that stand still. Houses with roof tiles need 90000 triangles, visitors about 14000, people 16000, weapons 6000. In the game the models keep their short names, such as `house`. `npm run progress` shows on http://localhost:5300 what is being built.

The townspeople, the food stalls, the police car and the two mascots Min and Mico have only this second version. `pack-models` takes them from the model library, a folder outside this repository; set `MODEL_LIBRARY` to its path. Without it their packed files in `public/assets/models/` stay as they are. Figures lose triangles only where their shape stays right in movement too: `tools/poses.mjs` works out eight poses for that.

`npm run draw-pictures` needs Google Chrome. The coin, the gift, the wand and the energy ball come from the original artwork, which is not in this repository (`tools/cut_assets.py`). The water balloon is drawn in `tools/drawings/`; after changing it, run `node tools/render_drawings.mjs`.

## Credits

Game and artwork: Vu Le Minh. Built with [Phaser](https://phaser.io) (MIT), [three.js](https://threejs.org) (MIT), [meshoptimizer](https://meshoptimizer.org) (MIT) and the fonts [Fredoka](https://fonts.google.com/specimen/Fredoka), [M PLUS Rounded 1c](https://fonts.google.com/specimen/M+PLUS+Rounded+1c) and [Mochiy Pop One](https://fonts.google.com/specimen/Mochiy+Pop+One) (all OFL 1.1).

Voices: VOICEVOX:白上虎太郎 (Bean), VOICEVOX:小夜 (Be), VOICEVOX:玄野武宏 (Dad), VOICEVOX:もち子(cv 明日葉よもぎ) (Mom), VOICEVOX:青山龍星 and VOICEVOX:四国めたん (the teachers), made with [VOICEVOX](https://voicevox.hiroshiba.jp). Anyone who reuses the clips must keep this credit, also in the Credits sheet of the game (`TEXT.sources` in `src/config/text.ts`), and follow the terms of VOICEVOX and of each character.
