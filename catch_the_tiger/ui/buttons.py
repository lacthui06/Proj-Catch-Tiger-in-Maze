# catch_the_tiger/ui/buttons.py
from __future__ import annotations
import pygame

class Button:
    def __init__(self, rect, text, font, color_idle, color_hover, on_click=None):
        self.rect = pygame.Rect(rect)
        self.text_str = text
        self.font = font
        self.color_idle = color_idle
        self.color_hover = color_hover
        self.on_click = on_click

    def draw(self, screen):
        mx, my = pygame.mouse.get_pos()
        hover = self.rect.collidepoint(mx, my)
        color = self.color_hover if hover else self.color_idle
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        label = self.font.render(self.text_str, True, (255,255,255))
        screen.blit(label, label.get_rect(center=self.rect.center))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.on_click:
                self.on_click()