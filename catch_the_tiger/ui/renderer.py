# catch_the_tiger/ui/renderer.py
from __future__ import annotations
import pygame
from catch_the_tiger.core.image_utils import load_and_scale
import os

COLORS = {
    'bg': (24,32,16),
    'unknown': (58,95,11),
    'scanned': (120,170,60),
    'signal': (255,165,0),
    'trap': (224,176,0),
    'tiger': (200,60,60),
    'grid': (35,50,25),
    'text': (230,230,230),
    'wall': (30, 30, 30),
    'agent': (80, 200, 255),
    'path': (255, 255, 100),           # Màu vàng cho path chính
    'path_history': (255, 180, 0),     # Màu cam cho lịch sử
    'path_current': (0, 255, 255)      # Màu cyan cho path hiện tại
}

class Renderer:
    def __init__(self, surface, cell_size=24, pad=16):
        self.surf = surface
        self.cell_size = cell_size
        self.pad = pad
        self.font = pygame.font.SysFont('consolas', 16)
        
        tiger_path = os.path.join(os.path.dirname(__file__), "..", "assets", "tiger.png")
        if os.path.exists(tiger_path):
            raw = pygame.image.load(tiger_path).convert_alpha()
            from catch_the_tiger.core.image_utils import crop_center
            cropped = crop_center(raw, (raw.get_width()//2, raw.get_height()//2))
            self.tiger_icon = pygame.transform.smoothscale(cropped, (self.cell_size, self.cell_size))
        else:
            self.tiger_icon = None

    def draw_grid(self, gs, show_tiger=False, draw_heatmap=True):
        rows, cols = gs.rows, gs.cols
        s = self.cell_size
        pad = self.pad
        
        for cell in gs.grid.cells:
            x = pad + cell.c * (s+2)
            y = pad + cell.r * (s+2)
            col = COLORS['unknown']
            if cell.state == 'trap': col = COLORS['trap']
            elif cell.state == 'scanned': col = COLORS['scanned']
            elif cell.state == 'signal': col = COLORS['unknown']
            pygame.draw.rect(self.surf, col, pygame.Rect(x,y,s,s), border_radius=4)

        if gs.walls:
            for idx in gs.walls:
                r, c = divmod(idx, cols)
                x = pad + c * (s+2)
                y = pad + r * (s+2)
                pygame.draw.rect(self.surf, COLORS['wall'], pygame.Rect(x,y,s,s), border_radius=4)

        if draw_heatmap:
            alpha = 120
            heat = pygame.Surface((s, s), pygame.SRCALPHA)
            for cell in gs.grid.cells:
                if (cell.idx in gs.walls): continue
                strength = max(0.0, min(1.0, cell.signal))
                heat.fill((0, int(strength*255), 0, alpha))
                x = pad + cell.c * (s+2)
                y = pad + cell.r * (s+2)
                self.surf.blit(heat, (x,y))

        ar, ac = divmod(gs.agent_idx, cols)
        ax = pad + ac * (s+2)
        ay = pad + ar * (s+2)
        pygame.draw.rect(self.surf, COLORS['agent'], pygame.Rect(ax,ay,s,s), border_radius=6)

        if show_tiger:
            tr, tc = divmod(gs.tiger_idx, cols)
            x = pad + tc * (s+2)
            y = pad + tr * (s+2)
            if self.tiger_icon:
                self.surf.blit(self.tiger_icon, (x, y))
            else:
                pygame.draw.rect(self.surf, COLORS['tiger'], pygame.Rect(x,y,s,s), border_radius=6)

    def draw_path(self, path: list[int], rows: int, cols: int, color=None, draw_dots=True, draw_line=True):
        """
        Vẽ đường đi với nhiều tùy chọn.
        
        Args:
            path: Danh sách các ô (indices)
            color: Màu tùy chỉnh (mặc định dùng COLORS['path'])
            draw_dots: Vẽ các chấm tròn tại mỗi ô
            draw_line: Vẽ đường nối giữa các ô
        """
        if not path:
            return

        s = self.cell_size
        s_half = s // 2
        pad = self.pad
        
        if color is None:
            color = COLORS.get('path', (255, 255, 100))
        
        # Vẽ đường nối (line) giữa các ô
        if draw_line and len(path) > 1:
            points = []
            for idx in path:
                r, c = divmod(idx, cols)
                x = pad + c * (s + 2) + s_half
                y = pad + r * (s + 2) + s_half
                points.append((x, y))
            
            # Vẽ line với độ dày phù hợp
            line_width = max(2, s // 8)
            pygame.draw.lines(self.surf, color, False, points, line_width)
        
        # Vẽ các chấm tròn
        if draw_dots:
            dot_radius = max(2, s // 6)
            for idx in path:
                r, c = divmod(idx, cols)
                x = pad + c * (s + 2) + s_half
                y = pad + r * (s + 2) + s_half
                pygame.draw.circle(self.surf, color, (x, y), dot_radius)
        
        # Vẽ điểm bắt đầu (màu xanh lá)
        if path:
            start_r, start_c = divmod(path[0], cols)
            start_x = pad + start_c * (s + 2) + s_half
            start_y = pad + start_r * (s + 2) + s_half
            pygame.draw.circle(self.surf, (0, 255, 0), (start_x, start_y), s_half // 2, 2)
        
        # Vẽ điểm kết thúc (màu đỏ)
        if path:
            end_r, end_c = divmod(path[-1], cols)
            end_x = pad + end_c * (s + 2) + s_half
            end_y = pad + end_r * (s + 2) + s_half
            pygame.draw.circle(self.surf, COLORS['tiger'], (end_x, end_y), s_half // 2, 2)

    def text(self, txt, x, y):
        img = self.font.render(txt, True, COLORS['text'])
        self.surf.blit(img, (x,y))