# catch_the_tiger/core/pathfinding.py
from __future__ import annotations
import heapq
from typing import Dict, List, Optional, Set, Tuple

def manhattan_idx(a: int, b: int, N: int, C: int) -> int: # << Sửa: Thêm C (số cột)
    ar, ac = divmod(a, C); br, bc = divmod(b, C) # << Sửa: Dùng C thay vì N
    return abs(ar-br) + abs(ac-bc)

def neighbors4_walkable(idx: int, N: int, C: int, walls: Set[int]): # << Sửa: Thêm C
    r, c = divmod(idx, C) # << Sửa: Dùng C
    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        rr, cc = r+dr, c+dc
        if 0 <= rr < N and 0 <= cc < C: # << Sửa: Dùng N (rows) và C (cols)
            nid = rr*C + cc # << Sửa: Dùng C
            if nid not in walls:
                yield nid

def astar(start: int, goal: int, N: int, C: int, walls: Set[int]) -> Tuple[Optional[List[int]], int]:
    """
    Trả về (path, peak_elements).
    Nếu không có path, trả về (None, peak_elements).
    """
    if start == goal:
        return [start], 0 # Trả về 0 phần tử nếu không cần chạy
        
    # === BẮT ĐẦU ĐO BỘ NHỚ A* ===
    peak_elements = 0
    # ============================

    openh: List[Tuple[int,int]] = []
    heapq.heappush(openh, (0, start))
    came: Dict[int, Optional[int]] = {start: None}
    g: Dict[int, int] = {start: 0}

    while openh:
        # === CẬP NHẬT BỘ NHỚ ĐỈNH ===
        current_elements = len(openh) + len(came) + len(g)
        if current_elements > peak_elements:
            peak_elements = current_elements
        # ===========================
    
        _, u = heapq.heappop(openh)
        if u == goal:
            # reconstruct
            path = []
            cur = u
            while cur is not None:
                path.append(cur)
                cur = came[cur]
            return path[::-1], peak_elements # Trả về path và peak_elements

        for v in neighbors4_walkable(u, N, C, walls): # << Sửa: Truyền C
            ng = g[u] + 1
            if v not in g or ng < g[v]:
                g[v] = ng
                came[v] = u
                f = ng + manhattan_idx(v, goal, N, C) # << Sửa: Truyền C
                heapq.heappush(openh, (f, v))
                
    return None, peak_elements # Trả về None và peak_elements