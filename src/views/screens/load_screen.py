from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog
import pygame

from src.views import theme
from src.views.app_view import AppView, Screen
from src.views.components.widgets.button import Button
from src.views.components.widgets.dropdown import Dropdown
from src.views.components.widgets.text_input import TextInput
from src.views.view_state import ViewState


class LoadScreen(Screen):
    def __init__(self, app_view: AppView) -> None:
        super().__init__(app_view.window_rect)
        self.app = app_view
        self.fonts = app_view.fonts

        self._status_ok: bool | None = None
        self._status_message: str = "Selecciona un archivo de escenario (.json) para validar."
        self._validation_details: list[str] = []

        self._build_ui()
        self._refresh_json_files()

    def _build_ui(self) -> None:
        card_w, card_h = 680, 440
        self.card_rect = pygame.Rect(
            (self.rect.width - card_w) // 2,
            (self.rect.height - card_h) // 2,
            card_w,
            card_h,
        )

        inner_x = self.card_rect.x + 28
        inner_w = card_w - 56

        self.file_dropdown = Dropdown(
            rect=pygame.Rect(inner_x, self.card_rect.y + 108, inner_w - 190, theme.CONTROL_HEIGHT),
            font=self.fonts.body,
            placeholder="No se encontraron .json en data/",
            on_change=self._on_dropdown_selected,
        )

        self.browse_button = Button(
            rect=pygame.Rect(
                self.file_dropdown.rect.right + 10,
                self.file_dropdown.rect.y,
                180,
                theme.CONTROL_HEIGHT,
            ),
            text="Examinar JSON...",
            font=self.fonts.small,
            on_click=self._on_browse_clicked,
            bg_color=theme.SURFACE_BG,
            hover_color=theme.SURFACE_HOVER,
        )

        self.path_input = TextInput(
            rect=pygame.Rect(inner_x, self.card_rect.y + 174, inner_w - 130, theme.CONTROL_HEIGHT),
            font=self.fonts.body,
            placeholder="Ruta del archivo JSON...",
            on_submit=lambda _: self._validate_and_load(),
        )

        self.validate_button = Button(
            rect=pygame.Rect(
                self.path_input.rect.right + 10,
                self.path_input.rect.y,
                120,
                theme.CONTROL_HEIGHT,
            ),
            text="Validar",
            font=self.fonts.body,
            on_click=self._validate_and_load,
        )

        self.validation_box = pygame.Rect(
            inner_x,
            self.card_rect.y + 224,
            inner_w,
            155,
        )

        self.continue_button = Button(
            rect=pygame.Rect(
                self.card_rect.right - 28 - 220,
                self.card_rect.bottom - 56,
                220,
                36,
            ),
            text="Continuar a Planificación",
            font=self.fonts.subtitle,
            on_click=self._on_continue,
            enabled=False,
            bg_color=theme.SUCCESS_COLOR,
        )

    def on_enter(self, view_state: ViewState) -> None:
        self._refresh_json_files()

    def _refresh_json_files(self) -> None:
        data_dir = Path("data")
        options: list[tuple[str, str]] = []
        if data_dir.exists() and data_dir.is_dir():
            for json_file in sorted(data_dir.glob("*.json")):
                options.append((str(json_file.as_posix()), json_file.name))

        self.file_dropdown.set_options(options, keep_selection=False)
        if options:
            self.path_input.text = options[0][0]
            self._validate_and_load()

    def _on_dropdown_selected(self, selected_path: str) -> None:
        self.path_input.text = selected_path
        self._validate_and_load()

    def _on_browse_clicked(self) -> None:
        root = tk.Tk()
        root.withdraw()
        try:
            chosen = filedialog.askopenfilename(
                title="Seleccionar archivo de escenario JSON",
                filetypes=[("Archivos JSON", "*.json"), ("Todos los archivos", "*.*")],
            )
        finally:
            root.destroy()

        if chosen:
            self.path_input.text = chosen
            self._validate_and_load()

    def _validate_and_load(self) -> None:
        raw_path = self.path_input.text.strip()
        if not raw_path:
            self._status_ok = False
            self._status_message = "Debes indicar la ruta de un archivo JSON."
            self._validation_details = []
            self.continue_button.enabled = False
            return

        result = self.app.commands.load_scenario(raw_path)
        self._status_ok = result.ok

        if not result.ok:
            self._status_message = f"Error de validación: {result.reason}"
            self._validation_details = []
            self.continue_button.enabled = False
            return

        self.app.ui_state.reset_for_new_scenario()
        vs = self.app.commands.build_view_state()
        self.app.view_state = vs

        self._status_message = "Escenario válido y listo para planificación."
        self._validation_details = [
            f"Presupuesto inicial: ${vs.available_budget:.0f} | Máx. torres (K): {vs.parameters.get('max_towers_k', 0)}",
            f"Grafo Elevado (G_E): {len(vs.vertices)} vértices, {len(vs.roads)} caminos, {len(vs.bridges)} puentes",
            f"Grafo Subterráneo (G_M): {len(vs.vertices_m)} vértices, {len(vs.edges_m)} corredores",
            f"Convoy enemigo: {len(vs.convoy_machines)} máquinas",
            f"Helicópteros: {len(vs.helicopters)}",            
        ]
        self.continue_button.enabled = True

    def _on_continue(self) -> None:
        if self._status_ok:
            self.app.transition_to("PLANNING")

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.file_dropdown.is_open:
            return self.file_dropdown.handle_event(event)

        if self.file_dropdown.handle_event(event):
            return True
        if self.browse_button.handle_event(event):
            return True
        if self.path_input.handle_event(event):
            return True
        if self.validate_button.handle_event(event):
            return True
        if self.continue_button.handle_event(event):
            return True
        return False

    def update(self, dt: float) -> None:
        self.path_input.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, theme.PANEL_BG, self.card_rect, border_radius=theme.BORDER_RADIUS)
        pygame.draw.rect(
            surface, theme.BORDER_COLOR, self.card_rect, width=1, border_radius=theme.BORDER_RADIUS
        )

        title = self.fonts.title.render("La derrota del General P. Tardo", True, theme.TEXT_COLOR)
        subtitle = self.fonts.body.render(
            "Carga y validación de escenario táctico", True, theme.MUTED_TEXT
        )
        surface.blit(title, (self.card_rect.x + 28, self.card_rect.y + 24))
        surface.blit(subtitle, (self.card_rect.x + 28, self.card_rect.y + 56))

        lbl_select = self.fonts.small.render("Escenarios detectados en carpeta data/:", True, theme.MUTED_TEXT)
        surface.blit(lbl_select, (self.file_dropdown.rect.x, self.file_dropdown.rect.y - 20))

        lbl_path = self.fonts.small.render("Ruta de escenario:", True, theme.MUTED_TEXT)
        surface.blit(lbl_path, (self.path_input.rect.x, self.path_input.rect.y - 20))

        self.file_dropdown.draw(surface)
        self.browse_button.draw(surface)
        self.path_input.draw(surface)
        self.validate_button.draw(surface)

        # Validation checklist box
        pygame.draw.rect(
            surface, theme.SURFACE_BG, self.validation_box, border_radius=theme.BORDER_RADIUS
        )
        border_col = (
            theme.SUCCESS_COLOR
            if self._status_ok is True
            else (theme.ERROR_COLOR if self._status_ok is False else theme.BORDER_COLOR)
        )
        pygame.draw.rect(
            surface, border_col, self.validation_box, width=1, border_radius=theme.BORDER_RADIUS
        )

        status_color = (
            theme.SUCCESS_COLOR
            if self._status_ok is True
            else (theme.ERROR_COLOR if self._status_ok is False else theme.TEXT_COLOR)
        )
        status_surf = self.fonts.subtitle.render(self._status_message, True, status_color)
        surface.blit(status_surf, (self.validation_box.x + 12, self.validation_box.y + 10))

        y = self.validation_box.y + 38
        for line in self._validation_details:
            item_surf = self.fonts.body.render(f"• {line}", True, theme.TEXT_COLOR)
            surface.blit(item_surf, (self.validation_box.x + 16, y))
            y += 22

        self.continue_button.draw(surface)
        self.file_dropdown.draw_expanded(surface)