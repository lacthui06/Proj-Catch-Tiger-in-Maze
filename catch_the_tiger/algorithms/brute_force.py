# catch_the_tiger/algorithms/brute_force.py
from __future__ import annotations
from .base import AlgoAPI, AlgoContext

class BruteForce(AlgoAPI):
    name = "Brute Force"
    
    def init(self, ctx: AlgoContext, agent_start_idx: int = 0, seed=None):
        self.ctx = ctx
        self.cursor = 0
        self.total = self.ctx.rows * self.ctx.cols
        self.exhaustive = True
        
    def next(self):
        while self.cursor < self.total:
            target = self.cursor
            self.cursor += 1
            if not self.ctx.isScanned(target):
                return {'action': 'scan', 'target': target}
        return {'action': 'stop'}

    def get_element_count(self) -> int:
        return 1