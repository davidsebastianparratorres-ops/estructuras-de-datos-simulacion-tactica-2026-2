import pygame
from typing import Any,Callable
from src.views import theme
from src.views.components.base_component import BaseComponent

class Dropdown(BaseComponent):
    def __init__(
        self,
        rect: pygame.Rect,
        font: pygame.font.Font,
        options: list[tuple[Any, str]] | None = None,
        placeholder: str = "Seleccionar...",
        on_change: Callable[[Any], None] | None = None,
        enabled: bool = True,
    ) -> None:
        super().__init__(rect)
        self.font = font
        self.options: list[tuple[Any, str]] = options or []
        self.placeholder = placeholder
        self.on_change = on_change
        self.enabled = enabled
        self.selected_index: int = 0 if self.options else -1
        self.is_open = False
        self.hovered_index = -1
    
    @property
    def selected_value(self) -> Any:
        if 0 <= self.selected_index < len(self.options):
            return self.options[self.selected_index][0]
        return None
    
    @property
    def selected_label(self) -> str:
        if 0 <= self.selected_index < len(self.options):
            return self.options[self.selected_index][1]
        return self.placeholder
    
    def set_options(self, options: list[tuple[Any, str]], keep_selection: bool = True) -> None:
        prev_val = self.selected_value if keep_selection else None
        self.options = options
        self.selected_index = -1
        if prev_val is not None:
            for idx, (val, _) in enumerate(self.options):
                if val == prev_val:
                    self.selected_index = idx
                    break
        if self.selected_index == -1 and self.options:
            self.selected_index = 0
            
    def _option_rect(self, index: int) -> pygame.Rect:
        return pygame.Rect(
            self.rect.x,
            self.rect.bottom + index * self.rect.height,
            self.rect.width,
            self.rect.height,
        )
        
    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            self.is_open = False
            return False

        if event.type == pygame.MOUSEMOTION and self.is_open:
            self.hovered_index = -1
            for idx in range(len(self.options)):
                if self._option_rect(idx).collidepoint(event.pos):
                    self.hovered_index = idx
                    break
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_open:
                for idx, (val, _) in enumerate(self.options):
                    if self._option_rect(idx).collidepoint(event.pos):
                        self.selected_index = idx
                        self.is_open = False
                        if self.on_change:
                            self.on_change(val)
                        return True
                self.is_open = False
                return self.rect.collidepoint(event.pos)

            if self.rect.collidepoint(event.pos):
                if self.options:
                    self.is_open = True
                return True
            
        return False
    
    def draw(self, surface: pygame.Surface) -> None:
        bg = theme.DISABLED_BG if not self.enabled else theme.SURFACE_BG
        fg = theme.DISABLED_TEXT if not self.enabled else theme.TEXT_COLOR
        border = theme.BORDER_FOCUS if self.is_open else theme.BORDER_COLOR
        
        prev_clip = surface.get_clip()
        surface.set_clip(self.rect)
        
        pygame.draw.rect(surface, bg, self.rect, border_radius=theme.BORDER_RADIUS)
        pygame.draw.rect(surface, border, self.rect, width=1, border_radius=theme.BORDER_RADIUS)
        
        label_surf = self.font.render(self.selected_label, True, fg)
        label_rect = label_surf.get_rect(midleft=(self.rect.x + theme.MARGIN, self.rect.centery))
        surface.blit(label_surf, label_rect)
        
        arrow = "▲" if self.is_open else "▼"
        
        arrow_surf = self.font.render(arrow, True, theme.MUTED_TEXT)
        arrow_rect = arrow_surf.get_rect(midright=(self.rect.right - theme.MARGIN, self.rect.centery))
        surface.blit(arrow_surf, arrow_rect)
        
        surface.set_clip(prev_clip)
        
    def draw_expanded(self, surface: pygame.Surface) -> None:
        """Draw the open menu list on top of sibling widgets."""
        if not self.is_open or not self.options:
            return
        
        for idx, (_, label) in enumerate(self.options):
            opt_rect = self._option_rect(idx)
            bg = theme.SURFACE_HOVER if idx == self.hovered_index else theme.PANEL_BG
            pygame.draw.rect(surface, bg, opt_rect)
            pygame.draw.rect(surface, theme.BORDER_COLOR, opt_rect, width=1)

            text_surf = self.font.render(label, True, theme.TEXT_COLOR)
            text_rect = text_surf.get_rect(midleft=(opt_rect.x + theme.MARGIN, opt_rect.centery))
            surface.blit(text_surf, text_rect)