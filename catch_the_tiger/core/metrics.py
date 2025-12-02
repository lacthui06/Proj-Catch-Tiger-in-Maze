
from __future__ import annotations
import time
from dataclasses import dataclass

@dataclass
class RunMetrics:
    steps: int = 0
    runtime_ms: float = 0.0
    cost: float = 0.0

class Timer:
    def __enter__(self):
        self.t0 = time.perf_counter()
        return self
    def __exit__(self, exc_type, exc, tb):
        self.t1 = time.perf_counter()
        self.elapsed_ms = (self.t1 - self.t0)*1000.0
