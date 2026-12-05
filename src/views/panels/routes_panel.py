from __future__ import annotations

import math
import pygame

from src.views import theme
from src.views.commands import Commands
from src.views.components.side_panel import Panel
from src.views.components.widgets.button import Button
from src.views.components.widgets.dropdown import Dropdown
from src.views.components.widgets.table import Table
from src.views.ui_state import UIState
from src.views.view_state import ViewState


class RoutesPanel(Panel):
    key = "routes"
    title = "Rutas"

    def __init__(
        self,
        rect: pygame.Rect,
        fonts: theme.Fonts,
        ui_state: UIState,
        commands: Commands,
    ) -> None:
        super().__init__(rect)
        self.fonts = fonts
        self.ui_state = ui_state
        self.commands = commands
        self.view_state = ViewState.empty()
        self._route_summary = "Selecciona origen, destino y medio."

        self.origin_dd = Dropdown(pygame.Rect(0, 0, 100, 28), fonts.small, placeholder="Origen")
        self.target_dd = Dropdown(pygame.Rect(0, 0, 100, 28), fonts.small, placeholder="Destino")
        self.mode_dd = Dropdown(
            pygame.Rect(0, 0, 100, 28),
            fonts.small,
            options=[
                ("walk", "A pie"),
                ("moto", "Motocicleta"),
                ("helicopter", "Helicóptero"),
            ],
        )

        self.calc_button = Button(
            rect=pygame.Rect(0, 0, 100, 30),
            text="Consultar Ruta",
            font=fonts.small,
            on_click=self._calculate_route,
        )
        self.clear_button = Button(
            rect=pygame.Rect(0, 0, 100, 30),
            text="Limpiar",
            font=fonts.small,
            on_click=self._clear_route,
            bg_color=theme.SURFACE_BG,
            hover_color=theme.SURFACE_HOVER,
        )

        self.corridors_table = Table(
            rect=pygame.Rect(0, 0, 100, 150),
            header_font=fonts.small,
            body_font=fonts.small,
            headers=["Corredor", "t(e)", "w(e)"],
            col_ratios=[0.42, 0.28, 0.30],
        )

    def on_state_changed(self, view_state: ViewState) -> None:
        self.view_state = view_state
        v_options = [(v["id"], f"{v['id']} ({v['type']})") for v in view_state.vertices]
        self.origin_dd.set_options(v_options, keep_selection=True)
        self.target_dd.set_options(v_options, keep_selection=True)

        rows = []
        for em in view_state.edges_m:
            e_id = em["id"]
            t_e = float(em.get("travel_time", 0.0))
            w_e = float(view_state.edge_weights_m.get(e_id, t_e))
            rows.append([f"{e_id} ({em['origin']}→{em['target']})", f"{t_e:.1f}s", f"{w_e:.2f}"])
        self.corridors_table.set_rows(rows)

    def _calculate_route(self) -> None:
        orig = self.origin_dd.selected_value
        targ = self.target_dd.selected_value
        mode = self.mode_dd.selected_value
        if not orig or not targ or not mode:
            return

        path = self.commands.preview_route(orig, targ, mode)
        self.ui_state.preview_route = path
        self.ui_state.preview_mode = mode

        if not path:
            self._route_summary = f"Sin ruta disponible ({orig} → {targ})."
            return

        est_time = self._estimate_path_time(path, mode)
        route_str = " → ".join(path)
        self._route_summary = f"{route_str} (~{est_time:.1f} s)"

    def _estimate_path_time(self, path: list[str], mode: str) -> float:
        vs = self.view_state
        if mode == "helicopter" and len(path) == 2:
            v1 = vs.get_vertex_e(path[0])
            v2 = vs.get_vertex_e(path[1])
            if v1 and v2 and vs.helicopters:
                dist = math.hypot(v2["x"] - v1["x"], v2["y"] - v1["y"])
                speed = float(vs.helicopters[0].get("speed", 1.0))
                return dist / max(speed, 0.1)
            return 0.0

        total = 0.0
        all_edges = vs.roads + vs.bridges
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            for edge in all_edges:
                if {edge["origin"], edge["target"]} == {u, v}:
                    t_val = edge["walk_time"] if mode == "walk" else edge["moto_time"]
                    if t_val is not None:
                        total += float(t_val)
                    break
        return total

    def _clear_route(self) -> None:
        self.ui_state.clear_route_preview()
        self._route_summary = "Ruta limpiada."

    def _sync_layout(self) -> None:
        pad = theme.PADDING
        w = max(40, self.rect.width - pad * 2)
        x = self.rect.x + pad

        self.origin_dd.rect = pygame.Rect(x, self.rect.y + 34, w, 28)
        self.target_dd.rect = pygame.Rect(x, self.rect.y + 70, w, 28)
        self.mode_dd.rect = pygame.Rect(x, self.rect.y + 106, w, 28)

        half_w = (w - 8) // 2
        self.calc_button.rect = pygame.Rect(x, self.rect.y + 144, half_w, 30)
        self.clear_button.rect = pygame.Rect(x + half_w + 8, self.rect.y + 144, half_w, 30)

        table_top = self.rect.y + 240
        table_h = max(80, self.rect.bottom - table_top - pad)
        self.corridors_table.rect = pygame.Rect(x, table_top, w, table_h)

    def handle_event(self, event: pygame.event.Event) -> bool:
        self._sync_layout()
        for dd in (self.origin_dd, self.target_dd, self.mode_dd):
            if dd.is_open:
                return dd.handle_event(event)

        if self.origin_dd.handle_event(event):
            return True
        if self.target_dd.handle_event(event):
            return True
        if self.mode_dd.handle_event(event):
            return True
        if self.calc_button.handle_event(event):
            return True
        if self.clear_button.handle_event(event):
            return True
        return self.corridors_table.handle_event(event)

    def draw(self, surface: pygame.Surface) -> None:
        self._sync_layout()
        prev_clip = surface.get_clip()
        surface.set_clip(self.rect)

        hdr = self.fonts.subtitle.render("Consulta de Rutas (G_E)", True, theme.TEXT_COLOR)
        surface.blit(hdr, (self.rect.x + theme.PADDING, self.rect.y + 10))

        self.origin_dd.draw(surface)
        self.target_dd.draw(surface)
        self.mode_dd.draw(surface)
        self.calc_button.draw(surface)
        self.clear_button.draw(surface)

        res_surf = self.fonts.small.render(self._route_summary, True, theme.ACCENT_COLOR)
        surface.blit(res_surf, (self.rect.x + theme.PADDING, self.rect.y + 184))

        cor_hdr = self.fonts.subtitle.render("Corredores G_M y Peligro w(e)", True, theme.TEXT_COLOR)
        surface.blit(cor_hdr, (self.rect.x + theme.PADDING, self.rect.y + 214))
        self.corridors_table.draw(surface)

        # Expanded dropdowns drawn last inside clip
        for dd in (self.origin_dd, self.target_dd, self.mode_dd):
            dd.draw_expanded(surface)

        surface.set_clip(prev_clip)