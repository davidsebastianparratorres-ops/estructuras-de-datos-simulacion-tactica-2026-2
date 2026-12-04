from typing import Callable
import pygame
from src.views import theme
from src.views.components.base_component import BaseComponent


class TabBar(BaseComponent):
    def __init__(
        self,
        rect: pygame.Rect,
        font: pygame.font.Font,
        on_tab_change: Callable[[str], None] | None = None,
    ) -> None:
        super().__init__(rect)
        self.font = font
        self.on_tab_change = on_tab_change
        self.tabs: list[tuple[str, str]] = []  # (tab_key, label)
        self.active_key: str | None = None

    def set_tabs(self, tabs: list[tuple[str, str]], active_key: str | None = None) -> None:
        self.tabs = list(tabs)
        if active_key is not None:
            self.active_key = active_key
        elif self.tabs and self.active_key not in {k for k, _ in self.tabs}:
            self.active_key = self.tabs[0][0]

    def _tab_rect(self, index: int) -> pygame.Rect:
        count = max(len(self.tabs), 1)
        tab_w = self.rect.width / count
        x = int(self.rect.x + index * tab_w)
        next_x = int(self.rect.x + (index + 1) * tab_w)
        return pygame.Rect(x, self.rect.y, next_x - x, self.rect.height)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self.rect.collidepoint(event.pos):
                return False
            for idx, (key, _) in enumerate(self.tabs):
                if self._tab_rect(idx).collidepoint(event.pos):
                    if self.active_key != key:
                        self.active_key = key
                        if self.on_tab_change:
                            self.on_tab_change(key)
                    return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        prev_clip = surface.get_clip()
        surface.set_clip(self.rect)

        pygame.draw.rect(surface, theme.BG_COLOR, self.rect)

        for idx, (key, label) in enumerate(self.tabs):
            t_rect = self._tab_rect(idx)
            is_active = key == self.active_key
            bg = theme.PANEL_BG if is_active else theme.SURFACE_BG
            fg = theme.TEXT_COLOR if is_active else theme.MUTED_TEXT

            pygame.draw.rect(surface, bg, t_rect)
            pygame.draw.rect(surface, theme.BORDER_COLOR, t_rect, width=1)

            if is_active:
                indicator = pygame.Rect(t_rect.x, t_rect.y, t_rect.width, 3)
                pygame.draw.rect(surface, theme.ACCENT_COLOR, indicator)

            text_surf = self.font.render(label, True, fg)
            text_rect = text_surf.get_rect(center=t_rect.center)
            surface.blit(text_surf, text_rect)

        surface.set_clip(prev_clip)