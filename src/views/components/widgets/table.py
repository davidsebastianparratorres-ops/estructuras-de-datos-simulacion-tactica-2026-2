from typing import Callable
import pygame
from src.views import theme
from src.views.components.base_component import BaseComponent


class Table(BaseComponent):
    def __init__(
        self,
        rect: pygame.Rect,
        header_font: pygame.font.Font,
        body_font: pygame.font.Font,
        headers: list[str],
        col_ratios: list[float] | None = None,
        on_row_select: Callable[[int], None] | None = None,
    ) -> None:
        super().__init__(rect)
        self.header_font = header_font
        self.body_font = body_font
        self.headers = headers
        self.col_ratios = col_ratios or [1.0 / max(len(headers), 1)] * len(headers)
        self.rows: list[list[str]] = []
        self.selected_row: int = -1
        self.scroll_offset: int = 0
        self.on_row_select = on_row_select

    def set_rows(self, rows: list[list[str]]) -> None:
        self.rows = rows
        max_scroll = max(0, len(self.rows) - self._visible_row_count())
        self.scroll_offset = min(self.scroll_offset, max_scroll)
        if self.selected_row >= len(self.rows):
            self.selected_row = -1

    def _visible_row_count(self) -> int:
        available_h = max(0, self.rect.height - theme.ROW_HEIGHT)
        return available_h // theme.ROW_HEIGHT

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEWHEEL and self.rect.collidepoint(pygame.mouse.get_pos()):
            max_scroll = max(0, len(self.rows) - self._visible_row_count())
            self.scroll_offset = max(0, min(max_scroll, self.scroll_offset - event.y))
            return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self.rect.collidepoint(event.pos):
                return False
            rel_y = event.pos[1] - (self.rect.y + theme.ROW_HEIGHT)
            if rel_y >= 0:
                clicked_idx = self.scroll_offset + (rel_y // theme.ROW_HEIGHT)
                if 0 <= clicked_idx < len(self.rows):
                    self.selected_row = clicked_idx
                    if self.on_row_select:
                        self.on_row_select(clicked_idx)
                    return True
        return False

    def _draw_row_cells(
        self,
        surface: pygame.Surface,
        values: list[str],
        y: int,
        font: pygame.font.Font,
        color: tuple[int, int, int],
    ) -> None:
        curr_x = float(self.rect.x)
        for idx, val in enumerate(values):
            col_w = self.rect.width * (self.col_ratios[idx] if idx < len(self.col_ratios) else 0.0)
            cell_rect = pygame.Rect(int(curr_x), y, int(col_w), theme.ROW_HEIGHT)
            text_surf = font.render(str(val), True, color)
            text_rect = text_surf.get_rect(midleft=(cell_rect.x + theme.MARGIN, cell_rect.centery))
            surface.blit(text_surf, text_rect)
            curr_x += col_w

    def draw(self, surface: pygame.Surface) -> None:
        prev_clip = surface.get_clip()
        surface.set_clip(self.rect)

        pygame.draw.rect(surface, theme.PANEL_BG, self.rect)

        # Header background
        header_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, theme.ROW_HEIGHT)
        pygame.draw.rect(surface, theme.SURFACE_BG, header_rect)
        self._draw_row_cells(surface, self.headers, self.rect.y, self.header_font, theme.ACCENT_COLOR)
        pygame.draw.line(
            surface,
            theme.BORDER_COLOR,
            (self.rect.x, header_rect.bottom),
            (self.rect.right, header_rect.bottom),
            width=1,
        )

        # Visible rows
        visible = self._visible_row_count()
        for i in range(visible):
            row_idx = self.scroll_offset + i
            if row_idx >= len(self.rows):
                break
            row_y = self.rect.y + theme.ROW_HEIGHT * (i + 1)
            row_rect = pygame.Rect(self.rect.x, row_y, self.rect.width, theme.ROW_HEIGHT)

            if row_idx == self.selected_row:
                bg = theme.SURFACE_HOVER
            elif i % 2 == 1:
                bg = theme.ROW_ALT_BG
            else:
                bg = theme.PANEL_BG

            pygame.draw.rect(surface, bg, row_rect)
            self._draw_row_cells(surface, self.rows[row_idx], row_y, self.body_font, theme.TEXT_COLOR)

        pygame.draw.rect(surface, theme.BORDER_COLOR, self.rect, width=1)
        surface.set_clip(prev_clip)