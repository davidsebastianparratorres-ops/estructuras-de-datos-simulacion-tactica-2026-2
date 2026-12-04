from typing import Callable
import pygame
from src.views import theme
from src.views.components.base_component import BaseComponent


class TextInput(BaseComponent):
    def __init__(
        self,
        rect: pygame.Rect,
        font: pygame.font.Font,
        placeholder: str = "",
        initial_text: str = "",
        on_submit: Callable[[str], None] | None = None,
        max_length: int = 120,
    ) -> None:
        super().__init__(rect)
        self.font = font
        self.placeholder = placeholder
        self.text = initial_text
        self.on_submit = on_submit
        self.max_length = max_length
        self.focused = False
        self._cursor_timer = 0.0
        self._cursor_visible = True
        
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.focused = self.rect.collidepoint(event.pos)
            if self.focused:
                self._cursor_visible = True
                self._cursor_timer = 0.0
            return self.focused

        if not self.focused or event.type != pygame.KEYDOWN:
            return False
        
        if event.key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
            return True
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.on_submit:
                self.on_submit(self.text)
            return True
        if event.unicode and event.unicode.isprintable() and len(self.text) < self.max_length:
            self.text += event.unicode
            return True

        return False
    
    def update(self, dt:float)-> None:
        if not self.focused:
            self._cursor_visible =False
            return
        
        self._cursor_timer +=dt
        if self._cursor_timer>=0.5:
            self._cursor_timer=0.0
            self._cursor_visible = not self._cursor_visible
            

    def draw(self, surface: pygame.Surface) -> None:
        border = theme.BORDER_FOCUS if self.focused else theme.BORDER_COLOR

        prev_clip = surface.get_clip()
        surface.set_clip(self.rect)

        pygame.draw.rect(surface, theme.SURFACE_BG, self.rect, border_radius=theme.BORDER_RADIUS)
        pygame.draw.rect(surface, border, self.rect, width=1, border_radius=theme.BORDER_RADIUS)

        display_text = self.text if self.text else self.placeholder
        color = theme.TEXT_COLOR if self.text else theme.MUTED_TEXT

        text_surf = self.font.render(display_text, True, color)
        text_rect = text_surf.get_rect(midleft=(self.rect.x + theme.MARGIN, self.rect.centery))
        surface.blit(text_surf, text_rect)

        if self.focused and self._cursor_visible:
            cursor_x = (
                text_rect.right + 2
                if self.text
                else self.rect.x + theme.MARGIN
            )
            pygame.draw.line(
                surface,
                theme.TEXT_COLOR,
                (cursor_x, self.rect.y + 6),
                (cursor_x, self.rect.bottom - 6),
                width=1,
            )

        surface.set_clip(prev_clip)