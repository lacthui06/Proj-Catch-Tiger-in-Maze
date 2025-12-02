# catch_the_tiger/core/grid.py
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Set
from .utils import RNG

@dataclass
class Cell:
    idx: int
    r: int
    c: int
    state: str
    signal: float
    cost: float

class Grid:
    def __init__(self, rows: int, cols: int, trap_ratio: float, trap_cost: float, rng: RNG):
        self.rows = rows # THAY N
        self.cols = cols # THAY N
        self.cells: List[Cell] = []
        
        total = rows * cols # Dùng rows * cols
        traps = set()
        for i in range(total):
            if rng.random() < trap_ratio:
                traps.add(i)
                
        for i in range(total):
            # Dùng self.cols để tính toán
            r, c = divmod(i, self.cols) 
            is_trap = (i in traps)
            self.cells.append(Cell(
                idx=i, r=r, c=c, state='unknown', signal=0.0, cost=(trap_cost if is_trap else 1.0)
            ))

    def reset_states(self):
        for cell in self.cells:
            if cell.state != 'trap':
                cell.state = 'unknown'
            cell.signal = 0.0