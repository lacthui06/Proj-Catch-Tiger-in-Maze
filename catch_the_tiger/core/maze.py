# catch_the_tiger/core/maze.py
from __future__ import annotations
from typing import List, Set, Tuple
from .utils import RNG

def generate_maze(rows: int, cols: int, rng: RNG, loop_factor: float = 0.1) -> List[List[int]]:
    """
    Sinh mê cung rows x cols kiểu DFS-carving.
    loop_factor: Xác suất đục tường để tạo đường tắt (0.0 = mê cung chuẩn, 1.0 = nát tường).
    """
    # Xử lý kích thước lẻ để thuật toán DFS hoạt động tốt nhất
    if rows % 2 == 0: rows -= 1
    if cols % 2 == 0: cols -= 1
        
    # 1: Tường, 0: Đường đi
    maze = [[1]*cols for _ in range(rows)]
    
    # Bắt đầu từ (1,1)
    stack = [(1,1)]
    maze[1][1] = 0
    directions = [(2,0),(-2,0),(0,2),(0,-2)]

    # === GIAI ĐOẠN 1: Sinh khung xương mê cung (Perfect Maze) ===
    while stack:
        r,c = stack[-1]
        rng.shuffle(directions)
        carved = False
        for dr,dc in directions:
            rr, cc = r+dr, c+dc
            # Kiểm tra biên (chừa 1 lớp tường bao quanh)
            if 1 <= rr < rows-1 and 1 <= cc < cols-1 and maze[rr][cc] == 1:
                maze[r+dr//2][c+dc//2] = 0 # Đục tường ở giữa
                maze[rr][cc] = 0           # Đục ô đích
                stack.append((rr,cc))
                carved = True
                break
        if not carved:
            stack.pop()
            
    # === GIAI ĐOẠN 2: Đục tường tạo vòng lặp (Multiple Paths) ===
    # Duyệt qua các bức tường bên trong (không đục tường bao quanh)
    if loop_factor > 0:
        for r in range(1, rows - 1):
            for c in range(1, cols - 1):
                if maze[r][c] == 1:
                    # Kiểm tra xem tường này có ngăn cách 2 đường đi không?
                    
                    # Tường ngăn cách Dọc (Trên đường - Dưới đường)
                    connects_vertical = (maze[r-1][c] == 0 and maze[r+1][c] == 0)
                    
                    # Tường ngăn cách Ngang (Trái đường - Phải đường)
                    connects_horizontal = (maze[r][c-1] == 0 and maze[r][c+1] == 0)
                    
                    if (connects_vertical or connects_horizontal):
                        # Đục tường dựa trên xác suất
                        if rng.random() < loop_factor:
                            maze[r][c] = 0

    return maze

def maze_walls_to_indices(maze: List[List[int]]) -> Set[int]:
    """Chuyển các tường thành tập chỉ số ô."""
    rows = len(maze)
    if rows == 0: return set()
    cols = len(maze[0])
    walls: Set[int] = set()
    for r in range(rows):
        for c in range(cols):
            if maze[r][c] == 1:
                walls.add(r*cols + c) 
    return walls

def first_open_cell(maze: List[List[int]]) -> int:
    rows = len(maze)
    if rows == 0: return 0
    cols = len(maze[0])
    for r in range(rows):
        for c in range(cols):
            if maze[r][c] == 0:
                return r*cols + c 
    return 0

def random_open_cell(maze: List[List[int]], rng: RNG) -> int:
    rows = len(maze)
    if rows == 0: return 0
    cols = len(maze[0])
    open_cells = [r*cols+c for r in range(rows) for c in range(cols) if maze[r][c] == 0] 
    return rng.choice(open_cells) if open_cells else 0