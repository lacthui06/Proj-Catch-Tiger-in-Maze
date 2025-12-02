# catch_the_tiger/core/env.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Set, Optional
from .grid import Grid
from .signal import compute_signals
from .utils import RNG
from .maze import generate_maze, maze_walls_to_indices, first_open_cell, random_open_cell

ENV_DEFAULTS = {
    "S0": 1.0, "k": 0.18, "sigma": 0.04,
    "moveAgent": True, "moveTiger": False,
    "maxSteps": 800, "useMaze": True
}

@dataclass
class GameState:
    rows: int # THAY N
    cols: int # THAY N
    grid: Grid
    tiger_idx: int
    agent_idx: int
    scanned: Set[int]
    step: int
    max_steps: int
    rng: RNG
    walls: Set[int]
    use_maze: bool
    dead_ends: Set[int] 

def create_env(rows: int, cols: int, seed: int | None, params: dict) -> GameState:
    rng = RNG(seed)
    use_maze = params.get("useMaze", True)
    
    # Ép maze dùng số lẻ
    if use_maze:
        if rows % 2 == 0: rows -= 1
        if cols % 2 == 0: cols -= 1

    # Dùng (rows, cols)
    grid = Grid(rows, cols, params.get("trapRatio", 0.08), params.get("trapCost", 3.0), rng)

    if use_maze:
        maze = generate_maze(rows, cols, rng) # Dùng (rows, cols)
        walls = maze_walls_to_indices(maze)
        agent_idx = first_open_cell(maze)
        tiger_idx = random_open_cell(maze, rng)
    else:
        walls = set()
        agent_idx = 0
        tiger_idx = rng.randint(0, rows * cols - 1) # Dùng (rows * cols)

    gs = GameState(
        rows=rows, # THAY N
        cols=cols, # THAY N
        grid=grid,
        tiger_idx=tiger_idx,
        agent_idx=agent_idx,
        scanned=set(),
        step=0,
        max_steps=params.get("maxSteps", 800),
        rng=rng,
        walls=walls,
        use_maze=use_maze,
        dead_ends=set()
    )
    # compute_signals lấy rows/cols từ grid
    compute_signals(grid, tiger_idx, params.get("S0",1.0), params.get("k",0.18), params.get("sigma",0.04), rng)
    return gs