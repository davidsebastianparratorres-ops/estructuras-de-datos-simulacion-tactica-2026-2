import pygame
from src.views import theme
from src.views.components.base_component import BaseComponent
from src.views.components.tab_bar import TabBar
from src.views.ui_state import UIState
from src.views.view_state import ViewState


class Panel(BaseComponent):
    key: str = ""
    title: str = ""

    def on_state_changed(self, view_state: ViewState) -> None:
        pass


class SidePanel(BaseComponent):
    TAB_BAR_HEIGHT = 36

    def __init__(
        self,
        rect: pygame.Rect,
        fonts: theme.Fonts,
        ui_state: UIState,
    ) -> None:
        super().__init__(rect)
        self.fonts = fonts
        self.ui_state = ui_state
        self.panels: dict[str, Panel] = {}
        self.panel_order: list[str] = []

        tab_rect = pygame.Rect(rect.x, rect.y, rect.width, self.TAB_BAR_HEIGHT)
        self.tab_bar = TabBar(tab_rect, fonts.small, on_tab_change=self._on_tab_selected)

    @property
    def content_rect(self) -> pygame.Rect:
        return pygame.Rect(
            self.rect.x,
            self.rect.y + self.TAB_BAR_HEIGHT,
            self.rect.width,
            max(0, self.rect.height - self.TAB_BAR_HEIGHT),
        )

    def add_tab(self, panel: Panel, key: str | None = None) -> None:
        tab_key = key or panel.key or panel.title.lower()
        panel.key = tab_key
        panel.rect = self.content_rect

        if tab_key not in self.panels:
            self.panel_order.append(tab_key)
        self.panels[tab_key] = panel

        tabs = [(k, self.panels[k].title) for k in self.panel_order]
        if self.ui_state.active_tab not in self.panels:
            self.ui_state.active_tab = self.panel_order[0]
        self.tab_bar.set_tabs(tabs, active_key=self.ui_state.active_tab)

    def clear_tabs(self) -> None:
        self.panels.clear()
        self.panel_order.clear()
        self.tab_bar.set_tabs([])

    def _on_tab_selected(self, tab_key: str) -> None:
        self.ui_state.active_tab = tab_key

    def get_active_panel(self) -> Panel | None:
        if self.ui_state.active_tab in self.panels:
            return self.panels[self.ui_state.active_tab]
        if self.panel_order:
            first_key = self.panel_order[0]
            self.ui_state.active_tab = first_key
            return self.panels[first_key]
        return None

    def on_state_changed(self, view_state: ViewState) -> None:
        for panel in self.panels.values():
            panel.on_state_changed(view_state)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.tab_bar.handle_event(event):
            return True
        active = self.get_active_panel()
        if active is not None:
            return active.handle_event(event)
        return False

    def update(self, dt: float) -> None:
        active = self.get_active_panel()
        if active is not None:
            active.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        prev_clip = surface.get_clip()
        surface.set_clip(self.rect)

        pygame.draw.rect(surface, theme.PANEL_BG, self.rect)
        self.tab_bar.draw(surface)

        active = self.get_active_panel()
        if active is not None:
            active.draw(surface)

        pygame.draw.rect(surface, theme.BORDER_COLOR, self.rect, width=1)
        surface.set_clip(prev_clip)