
from __future__ import annotations
import json

class ReplayLog:
    def __init__(self):
        self.events = []
    def add(self, t, action, idx, hit, signal):
        self.events.append({"t": t, "action": action, "idx": idx, "hit": hit, "signal": float(signal)})
    def to_json(self):
        return json.dumps({"events": self.events}, ensure_ascii=False, indent=2)
