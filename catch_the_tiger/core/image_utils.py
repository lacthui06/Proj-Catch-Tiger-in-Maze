# catch_the_tiger/core/image_utils.py
import pygame

def load_and_scale(path: str, size: tuple[int, int]) -> pygame.Surface:
    """Load ảnh và scale về kích thước cố định"""
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.smoothscale(img, size)

def crop_center(surface: pygame.Surface, crop_size: tuple[int, int]) -> pygame.Surface:
    """Cắt trung tâm của ảnh"""
    w, h = surface.get_size()
    cw, ch = crop_size
    x = max(0, (w - cw) // 2)
    y = max(0, (h - ch) // 2)
    rect = pygame.Rect(x, y, cw, ch)
    cropped = surface.subsurface(rect).copy()
    return cropped