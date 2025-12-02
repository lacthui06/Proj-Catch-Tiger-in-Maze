# catch_the_tiger/algorithms/genetic.py
from __future__ import annotations
import random
from .base import AlgoAPI, AlgoContext

class GeneticSearch(AlgoAPI):
    name = "Genetic"
    def init(self, ctx: AlgoContext, agent_start_idx: int = 0, seed=None):
        self.ctx = ctx
        self.r = random.Random(seed)
        self.pop_size = 30
        
        rows, cols = ctx.rows, ctx.cols
        total = rows * cols
        
        self.chrom_len = min(50, total)  # Giới hạn độ dài chromosome
        self.mut_rate = 0.2
        indices = [i for i in range(total)]
        
        # Tạo quần thể ban đầu
        self.pop = [self.r.sample(indices, self.chrom_len) for _ in range(self.pop_size)]
        self._eval_pop()

    def _fitness(self, chrom):
        score = 0.0
        seen = set()
        for idx in chrom:
            if self.ctx.isScanned(idx): score += 5.0
            if idx in seen: score += 1.0
            score += (1.0 - self.ctx.readSignal(idx))
            seen.add(idx)
        return score  # smaller is better

    def _eval_pop(self):
        self.scores = [self._fitness(ch) for ch in self.pop]
        self.best_idx = min(range(len(self.pop)), key=lambda i: self.scores[i])

    def _tournament(self, k=3):
        cand = self.r.sample(range(self.pop_size), k)
        cand.sort(key=lambda i: self.scores[i])
        return self.pop[cand[0]]

    def _crossover(self, p1, p2):
        cut = self.r.randint(1, self.chrom_len-2)
        child = p1[:cut] + [g for g in p2 if g not in p1[:cut]]
        return child[:self.chrom_len]

    def _mutate(self, child):
        if self.r.random() < self.mut_rate:
            a, b = self.r.sample(range(self.chrom_len), 2)
            child[a], child[b] = child[b], child[a]

    def next(self):
        # Tạo thế hệ mới
        new_pop = []
        for _ in range(self.pop_size):
            p1 = self._tournament()
            p2 = self._tournament()
            c = self._crossover(p1, p2)
            self._mutate(c)
            new_pop.append(c)
        self.pop = new_pop
        self._eval_pop()
        
        # Lấy mục tiêu từ chromosome tốt nhất
        best = self.pop[self.best_idx]
        for idx in best:
            if not self.ctx.isScanned(idx):
                return {'action':'scan', 'target': idx}
                
        # fallback: nếu chromosome tốt nhất toàn ô đã scan
        rows, cols = self.ctx.rows, self.ctx.cols
        total = rows * cols
        for i in range(total):
            if not self.ctx.isScanned(i):
                return {'action':'scan', 'target': i}
                
        return {'action':'stop'}