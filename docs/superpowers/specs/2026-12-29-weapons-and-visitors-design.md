# Weapons that fit and visitors with character: design of version 0.14

Author: Vu Le Minh
Date: 2026-12-29

## Goal

Every weapon should be the right one for something, and every visitor should call for a different answer. Today neither is true. The Plunger Bow reaches furthest, hits as hard per second as the Marble Blaster and has no weak side, and 53 kinds of visitors share four ways of behaving.

Measured on version 0.13.2 with a simulated player in 8 games per place:

| Place | So-so player, whole game | Blaster only, life of a visitor | Bow only, life of a visitor |
|---|---|---|---|
| Home Garden | 312 s | 2.3 s | 1.9 s |
| Rainy Day | 295 s | 2.4 s | 1.9 s |
| Snowy Day | 301 s | 2.4 s | 2.1 s |
| School Yard | 285 s | 2.6 s | 1.9 s |
| Sweet Shop | 295 s | 2.6 s | 1.9 s |
| Evening Park | 287 s | 2.7 s | 2.0 s |

All numbers are medians. The life of a visitor runs from its appearance to its pop, averaged over a game, without bosses and balloons. The bow wins everywhere.

Decisions taken with the author of the game:

- The right weapon does 1.5 times the damage, the wrong one half.
- The player changes weapons by hand; the bar shows a hint.
- Visitors that jump the fence go for the kids.
- Visitors fall into seven groups.

Out of scope: a move of its own for every kind, an automatic weapon change for the player, a choice of difficulty, and new 3D models.

## 1. Weapons

A hit is multiplied by one factor. Factors never add up. The first rule that applies counts:

1. The bow at less than 1.5 tiles: 0.2. The distance runs from the spot where the arrow started to the edge of the visitor it hits.
2. A boss, or a balloon of the bonus round: 1.
3. The group of the visitor, from the table below.
4. The place of the visitor, for the bat and the radish: 1.5 inside the yard, 0.5 outside.
5. Otherwise 1.

A visitor is inside when both its coordinates are at most `YARD.size`.

| Weapon | Damage | Hits per second | Range | 1.5 against | 0.5 against |
|---|---|---|---|---|---|
| Water Blaster | 1 | 3 | 5.2 | | |
| Tomato (splash 1.1, flies at 8.5, was 7) | 2.2 | 1.5 | 5 | swarm, thrower | jumper |
| Baseball Bat | 2.8 (was 2.2) | 2.2 | 1.7 | anyone inside | anyone outside, flyer, giant |
| Marble Blaster (1 bounce) | 0.65 (was 0.75) | 6 | 5 | swarm, jumper | giant |
| Plunger Bow | 2.1 (was 4.5) | 1 | 6.5 (was 8) | flyer, thrower | see rule 1 |
| Bubble Gun | 0.8 | 2.4 | 4.5 | | |
| Giant Radish | 4 | 1.3 | 2.1 | giant, anyone inside | anyone outside, flyer |

The radish does normal damage to jumpers, inside or outside.

Extra effects:

- A tomato keeps a thrower from throwing for 3 seconds.
- The bat flings a jumper or thief that survives the hit over the fence, to 1.5 tiles outside. It is dizzy for 1 second and then comes back. A thief drops the coins it carries inside the yard.
- A bubble holds a jumper or thief in the air for 1.5 seconds. The same visitor cannot be caught again for the next 3 seconds. All others are slowed as before.
- A splash or bounce takes the factor of each visitor it touches.

The rules cover the seven weapons of the kids. The sprinkler, arrow tower, smoke cannon, special moves, parents and teachers keep their damage. Prices, upgrade levels and the order in which weapons are found stay as they are. Bosses still take 1.5 times the damage while dizzy.

## 2. Visitors

Health is counted in water shots. A kid runs 3.3 tiles per second and has 4 hearts. The first fence has 6 hearts.

| Group | Health | Speed | Fence | Kids | Coins |
|---|---|---|---|---|---|
| giant | 28 | 0.65 | 1 heart every 3 s | stays outside | 7 |
| jumper | 4 | 2.4 | none | a pounce costs 1 heart | 2 |
| rammer | 7 | 1.5 | 2 hearts every 2.2 s | stays outside | 3 |
| thief | 6 | 1.3 | none | steals up to 6 coins | 4 |
| flyer | 8 | 1.2 | flies over it | rings that slow | 5 |
| thrower | 5 | 1.0 | none | a hit costs 1 heart | 3 |
| swarm | 2 each, 3 at a time | 1.7 | 1 heart every 5 s, each | stays outside | 1 each |

A kind may differ from its group by up to 20% in health and speed. Zigzag walkers keep their zigzag. Touching a visitor costs a heart as before, except for a jumper, which only hurts during its pounce.

| Place | giant | jumper | rammer | thief | flyer | thrower | swarm |
|---|---|---|---|---|---|---|---|
| Home Garden | thug | cat | dog, dizzy | thief | alien | | zombie |
| Snowy Day | bear | fox | | penguin | spirit | imp | frostling |
| Rainy Day | umibozu, namazu | kasa | rainboy, sawagani | kappa | terubozu, amabie | toad | shizuku |
| School Yard | schoolbag, chalkboard | scissors | notebook, gluestick | eraser, setsquare | paperplane | painttube | pencil |
| Sweet Shop | waffle, pudding | gummybear | donut, macaron, croissant | lollipop | cottoncandy | cupcake | cookie |
| Evening Park | nurikabe, yatai | kitsunebi | getas, kodama | karakasa | moonface, hinotama | azuki | chochin |

The Home Garden has no thrower, which keeps the first place easier, and Snowy Day has no rammer. The lists of the waves stay as they are. In the Home Garden, wave 1 brings rammers, jumpers and thieves, wave 2 adds flyers and a swarm, and wave 3 adds giants.

**Giant.** Is pushed only 20% as far as others and always drops a weapon, like the heavy visitors of today.

**Jumper.** Leaps over the fence in 0.4 seconds and runs to the nearest kid who is up, round the corner of the house if needed. At 1.8 tiles it crouches for 0.6 seconds and picks the spot where the kid stands at the start of the crouch. Then it pounces on that spot at 7 tiles per second, at most 2.2 tiles far. A kid within 0.6 tiles loses a heart. After the pounce it rests for 1.2 seconds and starts again. While both kids rest, it waits at the porch.

**Thrower.** Stops 2.5 tiles outside the fence. It throws every 3.2 seconds at a red mark next to the nearest kid, the first time after 1.6 seconds. The mark shows 1.4 seconds ahead, as it does now. The blaster reaches it from the fence, the bat and the radish do not.

**Swarm.** One entry in a wave list brings three members side by side. Each fills the special meter and the family meter by a third of the usual amount, and the three count as one visitor for the weapon drop. A boss that calls a swarm kind gets a single member. The little jellies of the Jelly King belong to this group for the weapon factors but keep their own numbers.

**Thief, flyer and rammer** behave as they do now.

## 3. Hints and effects

No text and no box covers the yard during a fight.

**Weapon bar.** The slot of the best weapon for the nearest visitor glows with a soft gold ring. It glows if the weapon in hand has a lower factor than 1.5 and a found weapon reaches 1.5. The bat and the radish are named only when the visitor can be hit from the grass. If nothing reaches 1.5 and the weapon in hand does less than the blaster would, or cannot reach the visitor, the blaster glows. The Bubble Gun is left alone as long as it is not weak, because its use is to hold and to slow. The hint changes at most every 1.5 seconds and is off during a boss fight. If several weapons reach 1.5, the first one in this list wins:

| Nearest visitor | Hint |
|---|---|
| giant, within reach | radish |
| jumper, outside | marble |
| jumper, inside | bat, marble |
| thief, inside | bat, radish |
| flyer | bow, unless it is closer than 1.5 tiles |
| thrower | bow, tomato |
| swarm | tomato, marble |
| rammer, or a thief outside | none, or the blaster |

**Hits.**

| | Picture | Sound |
|---|---|---|
| Factor 1.5 | A large burst of gold stars, the visitor is squashed flat | A bright pop |
| Factor 1 | As now | As now |
| Factor 0.5 | A small grey puff, the visitor hardly moves | A dull thud |
| Bow at close range | The arrow bounces back | Boing |

**Groups.** Giants take heavy steps with dust and a thump. Jumpers crouch and shiver before the pounce, with a whoosh when they leap. Swarm members are drawn at 70% of their size and squeak higher. Throwers swing an arm before the throw. A thief hit by the bat scatters its coins.

**Outside the fight.**

- The card at the start of a wave shows, under each visitor, the first found weapon from this list: giant radish; jumper bat, marble; thief bat, radish; flyer bow; thrower bow, tomato; swarm tomato, marble. No picture appears if none is found yet, or for a rammer.
- The Sticker Book shows the first weapon of the same list in the corner of every visitor met.
- The upgrade screen shows one short line about the weapon in hand, such as "Great inside the yard".

**Companion.** Chooses its weapon with the same factors and steps aside from a crouching jumper. Its strength follows the best weapon level found so far, so a player who changes weapons does not weaken it.

## 4. Code

- `src/logic/fit.ts` (new) holds the factors and the preference lists. It has no state and imports only the tuning. Damage, the companion, the hint, the wave card and the Sticker Book all ask this file, so a hint can never disagree with the rules.
- `src/logic/visitors.ts` (new) takes over the steps of ordinary visitors from `world.ts` (976 lines now) and adds the jumper and the thrower. It talks to the world through a host object, like `boss.ts` and `guardian.ts`.
- `src/config/tuning.ts` gets the seven groups with their numbers. Each entry of `ENEMIES` names its group and only what differs.
- A shot remembers where it started, for the rule about the bow. The `hit` event carries the factor, and the scene picks picture and sound from it.
- Saved stars, cards and met visitors keep their format.

## 5. Balance and tests

Simulated players, 8 games per place, medians for times:

| Player | Must reach |
|---|---|
| Stands still and holds the button | Wins the Home Garden, at most 1 Time Out in wave 1 |
| Blaster only | Wins all six places, at most 4 Time Outs in a game, none in wave 1 |
| So-so, newest weapon | Wins all six places, at most 3 Time Outs in a game, none in wave 1 |
| Follows the hint | Wins all six places, at most 4 Time Outs in a game, none in wave 1. In a duel, each weapon the bar names is at least 15% faster than the blaster |
| Bow only | Wins all six places. In a duel, slower than the blaster against every group except flyers and throwers. In whole games, the life of a visitor is at least 90% of the life with the blaster only |

A duel is one entry of a wave against Bean alone, with weapons of the lowest level. The clock starts when the visitors have reached their place and stops when all are gone.

The first version of these goals compared the life of a visitor in whole games. That cannot show what a weapon is worth: with every shot 1.5 times as strong, visitors lived only 4% shorter, because most of their life is the walk to the fence.

Results with the final numbers, in seconds:

| Group | Blaster | Named by the bar | Bow |
|---|---|---|---|
| giant | 9.8 | radish 4.0 | 13.2 |
| jumper | 1.2 | bat 0.5, marble 0.8 | 4.3 |
| rammer | 2.5 | | 2.9 |
| thief | 2.0 | bat 1.6, radish 0.6 | 2.9 |
| flyer | 2.8 | bow 2.1 | 2.1 |
| thrower | 2.0 | bow 1.3, tomato 1.4 | 1.3 |
| swarm | 2.4 | tomato 1.0, marble 1.3 | 3.2 |

The whole game of the so-so player stays within 20% of the times in the first table.

Each number in sections 1 and 2 may move by up to 30% from its starting value (for the bow: damage 2.5, range 8) to reach these goals. The order between groups stays: giants are the slowest with the most health, jumpers the fastest, and rammers do the most harm to the fence. A larger change needs a new decision by the author of the game.

Tests for single rules:

- Every weapon against every group, inside and outside, gives the factor of section 1, also for the bow at close range and for bosses.
- A jumper always crouches for 0.6 seconds first, and a kid who walks sideways is not hit.
- A thrower stands within reach of the blaster and out of reach of the bat and the radish.
- A visitor cannot be held in a bubble without a pause.
- The hint always names a found weapon with factor 1.5, or the blaster when the weapon in hand does less.

The browser playtests then run in all six places, with pictures to look at and the frame rate measured. Whether the new rules are fun cannot be measured. That needs a play session with the two players the game is made for.

## 6. Order of work

1. Factors, groups and numbers, with their tests.
2. Jumper and thrower.
3. Hints and effects.
4. Balance, playtests in the browser and the README.

All of this happens on the branch `version-0.14.0`. The public game changes only when `main` does.
