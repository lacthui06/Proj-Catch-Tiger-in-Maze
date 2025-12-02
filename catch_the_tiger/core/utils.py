# catch_the_tiger/core/utils.py
from __future__ import annotations
import math
import random

# Dùng cols thay N
def manhattan(a, b, cols):
    ar, ac = divmod(a, cols)
    br, bc = divmod(b, cols)
    return abs(ar-br) + abs(ac-bc)

# Dùng cols thay N
def euclid(a, b, cols):
    ar, ac = divmod(a, cols)
    br, bc = divmod(b, cols)
    return math.hypot(ar-br, ac-bc)

# Dùng rows, cols thay N
def neighbors4(idx: int, rows: int, cols: int):
    r, c = divmod(idx, cols)
    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        rr, cc = r+dr, c+dc
        # Kiểm tra theo rows, cols
        if 0 <= rr < rows and 0 <= cc < cols:
            yield rr * cols + cc # Tính index bằng cols

def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v

class RNG:
    def __init__(self, seed: int | None):
        self.r = random.Random(seed)
    def uniform(self, a, b): return self.r.uniform(a,b)
    def randint(self, a, b): return self.r.randint(a,b)
    def random(self): return self.r.random()
    def gauss(self, mu, sigma): return self.r.gauss(mu, sigma)
    def choice(self, seq): return self.r.choice(seq)
    def shuffle(self, seq): return self.r.shuffle(seq)