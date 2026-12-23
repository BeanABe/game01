# Peaceful House Defense: design of version 0.5

Author: Vu Le Minh
Date: 2026-12-22

## Goal

A short game that children can play on a computer or tablet: stop visitors, collect coins, upgrade, repeat. Version 0.2 answers the first play session, which asked for outfits, natural weapon poses, more kinds of visitors, a smaller yard, upgrades and weapon drops, and a better place for the fence hearts. Version 0.3 adds bosses and a companion that acts alone, and leaves the choice of weapon to the player. Version 0.4 gives coins and stars more to do, and adds special moves, outfit perks, five places, bonus rounds, music and voices. Version 0.5 lets the kids call Mom or Dad.

## Rules

- The player picks Bean or Be, an outfit for each kid, a place, then Easy or Challenge.
- Each place has five waves, from afternoon to night (the park starts at sunset). Every wave mixes several kinds of visitors.
- Fence bumpers (dog, dizzy man, big guy, zombie) take hearts from the fence. Sneakers (cat, thief) climb in, steal coins and run; popped on the way out, they drop what they took. Aliens float over the fence and send slowing rings.
- When everyone else is gone, the boss of the wave comes and two fence hearts are mended. Each boss has its own moves, announced by a red mark 1.2 seconds ahead (longer in Easy). Below half health it moves faster. A charging boss ends up dizzy and takes 50% more damage.
- The third visitor popped in each wave drops a new weapon, and so does the boss. A pickup never changes the weapon in the player's hand. Other drops are milk, an energy drink, a magic wand that dazzles everyone, and a gift with a random upgrade.
- A special move fills up over 42 seconds, faster with every popped visitor. Bean drops six water balloons, Be puts nearby visitors in bubbles. Within 2.2 tiles of each other the kids do both and mend two fence hearts.
- The second level of a lamp, sprinkler, tower or cannon asks for one of two directions, kept for the rest of the game.
- The pink family meter fills by itself in 110 seconds, by 6% per popped visitor and by 6% per lost fence heart, and is kept from wave to wave. When it is full the player calls Dad or Mom, who arrives as big as a boss, says one of six lines and fights for seven seconds, moving on after every second blow, also beyond the fence, in one of three outfits, never the same twice in a row. Alone, a parent takes 20% to 60% of the first boss's strength. Every weapon has its own effect on visitors and its own way of sending them off.
- Lamps, sprinkler, tower and cannon can be carried to any free spot on the grass while the game waits.
- A wave gives one star for finishing, one for a strong fence (no Time Out, and at most one heart lost in Easy or two in Challenge) and one for using the special move. The best result per wave and place is saved on the device.
- Coin Rain follows wave 2 and Balloon Pop follows wave 4. Each lasts ten seconds and nothing can go wrong in it.
- The upgrade screen opens after waves 1 to 4 and whenever the player taps Upgrades. Each house level adds three fence hearts and changes how the fence and garden look.
- If the fence runs out of hearts, a "Time Out!" cloud appears and the same wave starts again, a little easier each time. Coins and upgrades are kept.
- Touching a visitor costs a kid one heart. At zero hearts the kid sits down with milk for 4 seconds and gets up with full hearts.
- The other kid is the companion: it goes to the most urgent visitor, leaves alone those the player is dealing with, steps out of marked spots, and switches between the weapons found so far. It shoots at half the player's rate, collects treats and hands over milk.

## Numbers

| | Easy | Challenge |
|---|---|---|
| Fence hearts / kid hearts | 8 / 6 | 6 / 4 |
| Visitors in waves 1 to 5 | 7, 8, 8, 9, 11 | 40% more |
| Visitor speed | 70% | 100% |
| Shooting | Automatic | By hand |
| Upgrades | 80% of the price, one free pick after a wave | Full price |

`src/config/tuning.ts` is the source of truth once these numbers change.

## Places

| Place | Stars needed | What is different |
|---|---|---|
| Home Garden | 0 | The basic game |
| Rainy Day | 5 | Water does 30% more damage, visitors are 8% faster |
| Snowy Day | 12 | Its own visitors and bosses; they slide 2.2 times further when hit and walk 10% slower |
| School Yard | 20 | 40% chance of an extra coin from each visitor |
| Evening Park | 30 | Mostly aliens and zombies, 20% chance of an extra coin |

The cherry tree stands in the yard from the start. The koi pond arrives at 3 stars, the stone lantern at 6, the fox shrine at 10, the dog house at 25 and the rocket at 50. Each has a second picture with snow on it. There are 75 stars in all.

## Bosses

The order below is for the Home Garden. Rainy Day, School Yard and Evening Park shuffle the bosses, and Mega Cat Robot always comes last.

| Wave | Boss | Moves |
|---|---|---|
| 1 | Jelly King | Hops on the fence, splits into little jellies twice |
| 2 | Trash Muncher | Throws banana peels, stomps |
| 3 | Grumpy Pumpkin | Charges across the yard, stomps |
| 4 | Mother Ship | Sends slowing rings all around, calls visitors, stomps |
| 5 | Mega Cat Robot | Throws fish, charges, stomps, calls cats |

Snowy Day has its own five:

| Wave | Boss | Moves |
|---|---|---|
| 1 | Frost King | Hops on the fence, splits into frosty slimes twice |
| 2 | Grumpy Snowman | Throws snowballs, stomps |
| 3 | Baby Yeti | Rolls across the yard, stomps |
| 4 | Icicle Golem | Drops icicles, sends slowing rings all around, stomps |
| 5 | Snow Blower Bot | Slowing rings, charge, snowballs, calls a fox and a frosty slime, stomps |

## Structure

`logic/World` holds the state and rules. A scene passes it the time step and the players' input, draws the result and reacts to the events it reports. The input is keyed by kid, and a kid without input plays as the companion, so a second player needs only a second input source.

`logic/boss.ts` holds the boss moves and `logic/companion.ts` the decisions of the companion.

`audio/` makes effects and music with Web Audio. The Japanese shouts are recorded clips packed into one JSON file, because download managers intercept loose mp3 files. A shout waits until the other kid has finished, except for important ones. `save.ts` keeps stars, stickers and hidden decorations in the browser's local storage.

Each kid is a jointed paper doll cut from the artwork: body, two legs, one arm used twice, and a cape for the super hero. `KidView` swings the legs and points both arms at the weapon. `weaponLook.ts` says where each weapon is held.

A missing picture is replaced by a placeholder. The game pauses when its window loses focus. Buttons ignore a finger that was already down when they appeared.

## Checks

- Unit tests cover the rules. Simulated players check the balance.
- A browser test plays full games with keys, mouse and touch, and fails if a visitor never shows up, a bonus round is missing, stars are not saved, or the voices stay silent.
- Children try it on a real tablet.

## Later

A second player on the same device and more waves.
