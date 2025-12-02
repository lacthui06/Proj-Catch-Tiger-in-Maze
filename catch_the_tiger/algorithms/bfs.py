# catch_the_tiger/algorithms/bfs.py
from __future__ import annotations
from collections import deque
from .base import AlgoAPI, AlgoContext

class BFSExplore(AlgoAPI):
    name = "BFS"
    
    def init(self, ctx: AlgoContext, agent_start_idx: int = 0, seed=None):
        self.ctx = ctx
        self.vis = set()
        self.q = deque([agent_start_idx])
        self.vis.add(agent_start_idx)
        
    def next(self):
        while self.q:
            u = self.q.popleft()
            if not self.ctx.isScanned(u):
                for v in self.ctx.neighbors4(u):
                    if v not in self.vis:
                        self.vis.add(v)
                        self.q.append(v)
                return {'action':'scan', 'target': u}
            for v in self.ctx.neighbors4(u):
                if v not in self.vis:
                    self.vis.add(v)
                    self.q.append(v)
        return {'action':'stop'}
    
    def get_element_count(self) -> int:
        return len(self.vis) + len(self.q)