
# Catch The Tiger – Battle of Algorithms (Python + Pygame)

A visual algorithm arena where multiple search/optimization algorithms try to find a hidden tiger on a grid.
This version is **pure Python** using **pygame**, no web/CSS required.

## Features
- Grid world (10x10/20x20/30x30) with traps and noisy signals.
- Algorithms included (baseline working):
  - Brute Force
  - Greedy (signal-based)
  - BFS (frontier exploration)
  - A* (path planning + scanning)
  - PSO (simplified continuous-to-discrete)
  - Bat Algorithm (simplified, local random walk around best)
  - Genetic Algorithm (simple chromosome of target indices)

> Metaheuristics are **lightweight pedagogical implementations** to keep code compact and runnable in class.
  They choose scan targets based on continuous candidates, then round to the nearest cell.

## Run
```bash
pip install -r requirements.txt
python -m catch_the_tiger.main
```

## Controls
- **Space**: Pause/Resume
- **R**: Reset (same params, new seed)
- **Tab**: Cycle algorithms
- **Up/Down**: Change grid size preset (10/20/30)
- **Right/Left**: Speed step (delay)
- **S**: Save a screenshot
- **Esc**: Quit

## Configurable parameters
Edit `catch_the_tiger/core/env.py` (ENV_DEFAULTS).

## Notes
- Signals decrease linearly with distance + gaussian noise.
- If "agent movement" is disabled, algorithms directly "scan" cells. If enabled, A* will move agent.
- Replay/log basics printed to stdout; you can extend in `core/metrics.py` and `core/replay.py`.

Enjoy!
