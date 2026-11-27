# V7 Genre Factory — 專業遊戲玩法庫

Use only the requested genre. These TypeScript kernels are engine-independent starter logic, not full games, platform builds or official sports simulators. They use integer economy and a seeded PRNG where applicable; do not confuse simulation with actual player behavior. Choose game rules with the user, then bind the state to Cocos UI and input. Preserve existing project features. Keep all prices, rewards, roster rules and probabilities configurable in the actual game; constants in these starter kernels are examples, not recommended final balance.

## Modules and API

| Module | Entry points | Scope / next integration |
|---|---|---|
| football.ts | `FootballClub`, `fixtures`, `standings` | 11-player lineups, role counts, training, fitness, rest, signing/selling, youth, single round-robin, simplified seeded score, wages and home income. No on-field tactical simulation, injury engine, market negotiation, season rollover or licensing of real players. |
| pixel-puzzle.ts | `PixelPuzzle`, `generatePuzzle`, `clearGroup`, `moves`, `replay` | Four-neighbor same-color group of >=2, vertical gravity, score/combo, hint, undo, won/stuck, 2–12 colors, verified generated boards. Not match-3, screw puzzle, bead sorting or image reconstruction. |
| shop.ts | `Shop` | Daily generated walk-in/delivery orders, inventory, research, hiring, branch expansion, franchise royalties, order settlement, wages, expiry. No queues with real-time service, staff assignment, franchise contracts, or independent branch stocks. |
| rpg.ts | `RPG` | Turn-based attack, skill, guard, potion, enemy counterattack, XP, levels, equipment purchase, loot, recovery. No realtime collision, animation, skill tree, monster pathfinding or procedural dungeon beyond V3. |
| farm.ts | `Farm` | Plant, water, rain, growth, harvest, seasonal expiry, chicken/feed/egg sales. Seasons 28 days. No breeding, processing chain or crop genetics. |
| city.ts | `City` | Multi-cell footprints, road flood-fill from border, connected access, power allocation, population, income, demolition. No road traffic simulation, zoning demand or power-grid routing. |

## Usage

`runtime/src/genres.ts` exports all six modules. Copy all flat `runtime/src/*.ts` to an isolated project folder or use `scripts/init_game.py`. The Cocos session from V4 does not automatically bind genre-specific logic. Write adapters that consume snapshots and invoke commands on user actions; keep simulation out of rendering and avoid reward duplication. `snapshot()` returns a detached JSON-compatible snapshot for debugging/UI. These classes do **not** yet implement validated snapshot restore; use a project-specific save schema and migration, or replay persisted validated commands. Do not pass these snapshots to V4 `Saves` as if they were its `State`.

Run `cd runtime; npm test` and `node genres-demo.cjs <new-output-folder> 42`. The demo uses actual compiled modules and creates six JSON data sets plus the seed. It is not an interactive or rendered game. See `examples/genre-demo` for a generated example.

## Pixel puzzle construction and difficulty

Cells use 0 for empty, 1–12 for palette index. Coordinates are top-left origin, x right, y down. Generated boards have identical horizontal pairs (each pair of columns remains identical after removal and gravity). Every remaining nonempty cell therefore has a same-colored neighbor, so legal moves cannot produce a stuck board. A replayable solution certificate is generated and checked. Width must be even; width/height 2–64; custom boards up to 128×128. This guarantee is specific to these generated boards and the stated rules; arbitrary pixel-art boards may be unsolvable. The paired structure deliberately favors accessibility rather than strategic difficulty. The sample 60 levels use 480–672 cells and 3–12 colors, but solution length and color count are **not** a proven difficulty curve, and all boards are abstract grids, not farm-themed pixel pictures. `hint()` returns a legal group, not an optimal solution on arbitrary boards. `undo()` is unlimited in this starter. For a stricter puzzle, implement search/certificates, moves budget, power-ups and scoring tests before promising solvability.

## Acceptance and verification

1. Define precise genre rules and choose a minimal loop. Use V1/V5 design contracts for art/UI and V3 for worlds as needed.
2. Keep engine-independent state and deterministic seeds. On invalid or unaffordable operations, do not award or debit; some functions throw for invalid arguments. Test boundary cases, duplicate rewards and deterministic simulation.
3. Use project-owned data catalogs for prices, players, enemies, items and seeds; don't accept arbitrary client-authored prices/stats in a network game. No server trust or anti-cheat in this library.
4. Test the actual genre with its rules, not only V6 generic simulation. Use V6 gate for release evidence. Do not claim human difficulty, real-device profiling or successful Cocos integration from these Node tests.
5. Preserve V1–V6 modules and report remaining tasks. Use actual image generation for finished graphics, not synthetic example JSON or placeholders.
