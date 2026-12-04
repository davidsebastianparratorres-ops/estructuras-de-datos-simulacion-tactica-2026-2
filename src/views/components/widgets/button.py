import pygame
from typing import Callable
from src.views import theme
from src.views.components.base_component import BaseComponent

class Button(BaseComponent):
    def __init__(
        self,
        rect:pygame.Rect,
        text: str,
        font: pygame.font.Font,
        on_click: Callable[[],None],
        enabled:bool=True,
        bg_color: tuple[int,int,int]=theme.ACCENT_COLOR,
        hover_color: tuple[int,int,int]=theme.ACCENT_HOVER,
        )->None:
        super().__init__(rect)
        self.text =text
        self.font = font
        self.on_click = on_click
        self.enabled=enabled
        self.bg_color=bg_color
        self.hover_color=hover_color
        self.hovered = False
        
    def handle_event(self, event: pygame.event.Event)->bool:
        if not self.enabled:
            self.hovered = False
            return False
        if event.type == pygame.MOUSEMOTION:
            self.hovered= self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()
                return True
        return False
    
    def draw(self, surface:pygame.Surface)->None:
        
        if not self.enabled:
            bg = theme.DISABLED_BG
            fg = theme.DISABLED_TEXT
        else:
            bg= self.hover_color if self.hovered else self.bg_color
            fg= theme.TEXT_COLOR
            
        prev_clip = surface.get_clip()
        surface.set_clip(self.rect)
        
        pygame.draw.rect(surface, bg, self.rect, border_radius=theme.BORDER_RADIUS)
        pygame.draw.rect(surface, theme.BORDER_COLOR, self.rect, width=1, border_radius=theme.BORDER_RADIUS)
        
        text_surf= self.font.render(self.text, True, fg)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

        surface.set_clip(prev_clip)
        