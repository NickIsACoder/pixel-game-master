# V6 demo — reproducible development evidence

- `scan.json`: static scan of an isolated V4 starter, not a real Creator project. Missing `.meta` is expected prior to importing into Creator.
- `plan.json`: template task dependencies; no tasks are claimed completed.
- `levels.json`: seed 42, 60 orthogonal mazes, 21x21 tiles, shortest route 4–122 steps in 2-step increments. These are logic grids, not finished game art.
- `balance.json`: actual V4 runtime with 100 runs per policy, 30 days, 12 actions/day, target 500 coins. Sales-focused median 781 coins (100/100 reached target, median 19 days among successes); upgrade-focused median 91 coins (0/100 reached target). Upgrade costs in this demo have no revenue benefit. Repeated failed claims/upgrades are counted as blocked actions. This is a synthetic scenario, not a recommendation or human playtest.
- `gate.json`: all required release evidence missing by design, so not ready. No Cocos or platform build has run.
- `decisions.json`: sample decision journal only.
