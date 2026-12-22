# Peaceful House Defense: first playable version

Author: Vu Le Minh
Date: 2026-12-22

## Goal

A short game that children can try on a computer or tablet, to find out whether the core loop is fun before more is built: stop visitors, collect coins, upgrade, repeat.

## Rules

- The player picks Bean or Be, then Easy or Challenge. The two choices are independent.
- There are three waves: dogs, cats, then both. An upgrade break follows waves 1 and 2.
- Dogs run up the path and bump the gate. Each bump costs the gate one heart.
- Cats jump the fence, pick up coins from the lawn or take three from the piggy bank, and run off. A cat popped on the way out drops what it took.
- If the gate runs out of hearts, a "Time Out!" cloud appears and the same wave starts again. Coins and upgrades are kept.
- Touching a visitor costs a kid one heart. At zero hearts the kid sits down for 4 seconds and gets up with full hearts.
- The other kid is the companion: it follows, shoots at 45% of the player's rate, collects treats and hands over milk when the player is at half hearts or less.

## Starting numbers

| | Easy | Challenge |
|---|---|---|
| Gate hearts / kid hearts | 8 / 6 | 5 / 4 |
| Visitors in waves 1, 2, 3 | 4, 5, 7 | 7, 9, 13 |
| Shots to pop a dog / cat | 3 / 2 | 5 / 4 |
| Visitor speed | 70% | 100% |
| Shooting | Automatic | By hand |
| Upgrades | One free pick | Bought with coins |

The upgrades are a stronger blaster, a sprinkler at a fixed spot near the gate, and a gate repair. `src/config/tuning.ts` is the source of truth once these numbers change.

## Structure

`logic/World` holds the state and rules. A scene passes it the time step and the players' input, draws the result and reacts to the events it reports. The input is keyed by kid, and a kid without input plays as the companion, so a second player needs only a second input source.

A missing picture is replaced by a placeholder. The game pauses when its window loses focus. Buttons ignore a finger that was already down when they appeared.

## Checks

- Unit tests cover the rules. Simulated players check the balance: Easy is won by a child who never moves, and Challenge is lost without input.
- A browser test plays full games with keys, mouse and touch.
- Children try it on a real tablet.

## Later

The other weapons, visitors, towers and outfits, house upgrades, and the evening and night waves.
