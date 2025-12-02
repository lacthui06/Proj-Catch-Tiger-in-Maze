# catch_the_tiger/algorithms/dfs.py
from __future__ import annotations
from .base import AlgoAPI, AlgoContext

class DFSExplore(AlgoAPI):
    name = "DFS"
    
    def init(self, ctx: AlgoContext, agent_start_idx: int = 0, seed=None):
        self.ctx = ctx
        self.vis = set()
        self.stack = [agent_start_idx] 
    
    def next(self):
        while self.stack:
            u = self.stack.pop()
            if u in self.vis:
                continue
            self.vis.add(u)
            neighbors = self.ctx.neighbors4(u)
            for v in neighbors:
                if v not in self.vis:
                    self.stack.append(v)
            if not self.ctx.isScanned(u):
                return {'action':'scan', 'target': u}
        return {'action':'stop'}
    
    def get_element_count(self) -> int:
        return len(self.vis) + len(self.stack)