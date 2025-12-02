# catch_the_tiger/algorithms/greedy.py
from __future__ import annotations
import heapq
from .base import AlgoAPI, AlgoContext

class Greedy(AlgoAPI):
    """
    Greedy Best-First Search (Priority Queue - Classic)."""
    name = "Greedy"
    
    def init(self, ctx: AlgoContext, agent_start_idx: int = 0, seed=None):
        self.ctx = ctx
        self.pq = []
        self.vis = set()
        s = self.ctx.readSignal(agent_start_idx)
        heapq.heappush(self.pq, (-s, agent_start_idx))
        self.vis.add(agent_start_idx)

    def next(self):
        if not self.pq:
            return {'action': 'stop'}
        neg_sig, u = heapq.heappop(self.pq)
        for v in self.ctx.neighbors4(u):
            if v not in self.vis:
                self.vis.add(v)
                sig = self.ctx.readSignal(v)
                heapq.heappush(self.pq, (-sig, v))
        if not self.ctx.isScanned(u):
            return {'action': 'scan', 'target': u}
        while self.pq:
            neg_sig, u = heapq.heappop(self.pq)
            
            for v in self.ctx.neighbors4(u):
                if v not in self.vis:
                    self.vis.add(v)
                    sig = self.ctx.readSignal(v)
                    heapq.heappush(self.pq, (-sig, v))
            
            if not self.ctx.isScanned(u):
                return {'action': 'scan', 'target': u}

        return {'action': 'stop'}

    def get_element_count(self) -> int:
        return len(self.vis) + len(self.pq)