from __future__ import annotations

from typing import Callable
import pygame

from src.views import theme
from src.views.components.side_panel import Panel
from src.views.components.widgets.button import Button
from src.views.components.widgets.table import Table
from src.views.ui_state import UIState
from src.views.view_state import ViewState


class ParamsPanel(Panel):
    key = "params"
    title = "Parámetros"

    def __init__(
        self,
        rect: pygame.Rect,
        fonts: theme.Fonts,
        ui_state: UIState,
        on_fit_map: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(rect)
        self.fonts = fonts
        self.ui_state = ui_state
        self.on_fit_map = on_fit_map
        self.view_state = ViewState.empty()

        self.params_table = Table(
            rect=pygame.Rect(0, 0, 100, 170),
            header_font=fonts.small,
            body_font=fonts.small,
            headers=["Parámetro", "Valor"],
            col_ratios=[0.65, 0.35],
        )

        self._toggle_buttons: list[tuple[str, str, Button]] = []
        self._build_controls()

    def _build_controls(self) -> None:
        toggles = [
            ("show_gm", "Capa Laberinto (G_M)"),
            ("show_ge", "Capa Elevada (G_E)"),
            ("show_mst", "Árbol Expansión Mínima (T_E)"),
            ("show_surveillance_radius", "Radio Vigilancia (RV)"),
            ("show_effective_range", "Alcance Efectivo (Ref)"),
        ]
        self._toggle_buttons.clear()
        for attr_name, label in toggles:
            btn = Button(
                rect=pygame.Rect(0, 0, 100, 28),
                text=label,
                font=self.fonts.small,
                on_click=lambda a=attr_name: self._toggle_layer(a),
            )
            self._toggle_buttons.append((attr_name, label, btn))

        self.fit_button = Button(
            rect=pygame.Rect(0, 0, 100, 30),
            text="Centrar Mapa",
            font=self.fonts.small,
            on_click=self._handle_fit_map,
            bg_color=theme.SURFACE_BG,
            hover_color=theme.SURFACE_HOVER,
        )

    def _toggle_layer(self, attr_name: str) -> None:
        current = bool(getattr(self.ui_state, attr_name, False))
        setattr(self.ui_state, attr_name, not current)

    def _handle_fit_map(self) -> None:
        if self.on_fit_map:
            self.on_fit_map()

    def on_state_changed(self, view_state: ViewState) -> None:
        self.view_state = view_state
        p = view_state.parameters
        built_towers = sum(1 for t in view_state.towers if t.get("is_built"))
        rows = [
            ["Presupuesto actual", f"${view_state.available_budget:.0f}"],
            ["Máx. torres (K)", f"{built_towers} / {p.get('max_towers_k', 0)}"],
            ["Ref. tiempo (D0)", f"{p.get('d0_time_reference', 0)} s"],
            ["Factor altura (β)", f"{p.get('beta_height', 0)}"],
            ["Factor peligro (α)", f"{p.get('alpha_danger', 0)}"],
            ["Reconstrucción puente", f"{p.get('bridge_rebuild_time', 0)} s"],
            ["Obreros disponibles", f"{view_state.available_repair_workers}"],
        ]
        self.params_table.set_rows(rows)

    def _sync_layout(self) -> None:
        pad = theme.PADDING
        w = max(40, self.rect.width - pad * 2)
        self.params_table.rect = pygame.Rect(self.rect.x + pad, self.rect.y + 34, w, 200)

        y = self.params_table.rect.bottom + 34
        for _, _, btn in self._toggle_buttons:
            btn.rect = pygame.Rect(self.rect.x + pad, y, w, 28)
            y += 34

        self.fit_button.rect = pygame.Rect(self.rect.x + pad, y + 6, w, 30)

    def handle_event(self, event: pygame.event.Event) -> bool:
        self._sync_layout()
        if self.params_table.handle_event(event):
            return True
        for _, _, btn in self._toggle_buttons:
            if btn.handle_event(event):
                return True
        if self.fit_button.handle_event(event):
            return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        self._sync_layout()
        prev_clip = surface.get_clip()
        surface.set_clip(self.rect)

        hdr1 = self.fonts.subtitle.render("Parámetros del Escenario", True, theme.TEXT_COLOR)
        surface.blit(hdr1, (self.rect.x + theme.PADDING, self.rect.y + 10))
        self.params_table.draw(surface)

        hdr2 = self.fonts.subtitle.render("Capas del Mapa", True, theme.TEXT_COLOR)
        surface.blit(hdr2, (self.rect.x + theme.PADDING, self.params_table.rect.bottom + 10))

        for attr_name, label, btn in self._toggle_buttons:
            active = bool(getattr(self.ui_state, attr_name, False))
            btn.text = f"[ON] {label}" if active else f"[OFF] {label}"
            btn.bg_color = theme.ACCENT_COLOR if active else theme.SURFACE_BG
            btn.hover_color = theme.ACCENT_HOVER if active else theme.SURFACE_HOVER
            btn.draw(surface)

        self.fit_button.draw(surface)
        surface.set_clip(prev_clip)