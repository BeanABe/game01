# Weapons that fit and visitors with character: plan of work

Author: Vu Le Minh
Date: 2026-12-29

The design is in `docs/superpowers/specs/2026-12-29-weapons-and-visitors-design.md`. All work is on the branch `version-0.14.0`. `main` stays untouched.

## Task 1: factors, groups, numbers

- [x] `tests/fit.test.ts`: every weapon against every group, inside and outside, the bow at close range, bosses, the hint.
- [x] `src/config/tuning.ts`: `GROUPS`, `FIT`, `ENEMIES` built from the groups, bow damage.
- [x] `src/logic/fit.ts`: `fitOf(weapon, visitor, gap)`, `TIPS`, `tipFor(group, owned)`, `hintFor(visitor, gap, inHand, owned)`.
- [x] `src/logic/world.ts`: `hurt` multiplies by the factor, `Shot.from`, the `hit` event carries `fit`, three swarm members per entry, extra effects of tomato, bat and bubble.

## Task 2: jumper and thrower

- [x] `tests/visitors.test.ts`: crouch time, a kid who walks sideways is safe, reach of the thrower, no endless bubble, bat fling.
- [x] `src/logic/visitors.ts`: `stepVisitor(e, host, dt, speed)` with the steps moved out of `world.ts`.
- [x] `src/logic/companion.ts`: weapon choice with `fitOf`, a step aside from a crouching jumper.

## Task 3: hints and effects

- [x] `EnemyView`, `GameScene`, `sfx`: hit pictures and sounds for each factor, crouch, throw, heavy steps, small swarm members.
- [x] Gold ring in the weapon bar, icons on the wave card and in the Sticker Book, one line in the upgrade screen.

## Task 4: balance and release

- [x] Simulated players of section 5 of the design, 8 games per place, in `tests/balance.test.ts`.
- [x] `npx vitest run`, `npx tsc --noEmit`, all checks of `tools/playtest.mjs`, `npm run build`.
- [x] README, version 0.14.0, push the branch.
