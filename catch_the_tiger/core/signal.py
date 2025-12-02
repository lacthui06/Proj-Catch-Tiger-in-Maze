# catch_the_tiger/core/signal.py
from __future__ import annotations
from .utils import euclid, RNG

def compute_signals(grid, tiger_idx: int, S0: float, k: float, sigma: float, rng: RNG):
    cols = grid.cols # Lấy cols từ grid
    
    for cell in grid.cells:
        d = euclid(cell.idx, tiger_idx, cols) # Dùng cols
        s = max(0.0, S0 - k * d)
        if sigma > 0:
            s += rng.gauss(0.0, sigma)
        cell.signal = max(0.0, s)
        if cell.state != 'trap':
            if cell.signal > 0:
                cell.state = 'signal'