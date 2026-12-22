# Peaceful House Defense: design of version 0.3

Author: Vu Le Minh
Date: 2026-12-22

## Goal

A short game that children can play on a computer or tablet: stop visitors, collect coins, upgrade, repeat. Version 0.2 answers the first play session, which asked for outfits, natural weapon poses, more kinds of visitors, a smaller yard, upgrades and weapon drops, and a better place for the fence hearts. Version 0.3 adds bosses and a companion that acts alone, and leaves the choice of weapon to the player.

## Rules

- The player picks Bean or Be, an outfit for each kid, then Easy or Challenge.
- There are five waves, from afternoon to night. Every wave mixes several kinds of visitors.
- Fence bumpers (dog, dizzy man, big guy, zombie) take hearts from the fence. Sneakers (cat, thief) climb in, steal coins and run; popped on the way out, they drop what they took. Aliens float over the fence and send slowing rings.
- When everyone else is gone, the boss of the wave comes and two fence hearts are mended. Each boss has its own moves, announced by a red mark 1.2 seconds ahead (longer in Easy). Below half health it moves faster. A charging boss ends up dizzy and takes 50% more damage.
- The third visitor popped in each wave drops a new weapon, and so does the boss. A pickup never changes the weapon in the player's hand. Other drops are milk, an energy drink, a magic wand that dazzles everyone, and a gift with a random upgrade.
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
| Upgrades | 60% of the price, one free pick after a wave | Full price |

`src/config/tuning.ts` is the source of truth once these numbers change.

## Bosses

| Wave | Boss | Moves |
|---|---|---|
| 1 | Jelly King | Hops on the fence, splits into little jellies twice |
| 2 | Trash Muncher | Throws banana peels, stomps |
| 3 | Grumpy Pumpkin | Charges across the yard, stomps |
| 4 | Mother Ship | Sends slowing rings all around, calls visitors, stomps |
| 5 | Mega Cat Robot | Throws fish, charges, stomps, calls cats |

## Structure

`logic/World` holds the state and rules. A scene passes it the time step and the players' input, draws the result and reacts to the events it reports. The input is keyed by kid, and a kid without input plays as the companion, so a second player needs only a second input source.

`logic/boss.ts` holds the boss moves and `logic/companion.ts` the decisions of the companion.

Each kid is a jointed paper doll cut from the artwork: body, two legs, one arm used twice, and a cape for the super hero. `KidView` swings the legs and points both arms at the weapon. `weaponLook.ts` says where each weapon is held.

A missing picture is replaced by a placeholder. The game pauses when its window loses focus. Buttons ignore a finger that was already down when they appeared.

## Checks

- Unit tests cover the rules. Simulated players check the balance.
- A browser test plays full games with keys, mouse and touch, and fails if any kind of visitor never shows up or the house cannot be upgraded.
- Children try it on a real tablet.

## Later

A second player on the same device, more waves, and music.
