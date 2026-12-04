from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class UIState:
    # Navigation & tabs
    active_screen: str = "LOAD"          # "LOAD" | "PLANNING" | "SIMULATION" | "RESULT"
    active_tab: str = "params"

    # Camera / MapView transformations
    camera_offset_x: float = 0.0
    camera_offset_y: float = 0.0
    camera_zoom: float = 1.0

    # Map & entity selection
    selected_vertex_id: str | None = None
    selected_edge_id: str | None = None
    selected_soldier_ids: list[str] = field(default_factory=list)

    # Proposed route preview (used by TransportPanel and MapView highlight)
    preview_route: list[str] = field(default_factory=list)
    preview_mode: str | None = None

    # Map layer visibility toggles (RV and effective range are separate layers)
    show_gm: bool = True
    show_ge: bool = True
    show_mst: bool = True
    show_surveillance_radius: bool = True
    show_effective_range: bool = False

    # Simulation playback speed (lives in view, never in backend)
    speed_factor: int = 1                # 0 (pause), 1, 2, 4
    previous_speed_factor: int = 1

    # Result overlay modal state
    show_result_log_modal: bool = False

    def clear_selection(self) -> None:
        self.selected_vertex_id = None
        self.selected_edge_id = None
        self.selected_soldier_ids.clear()

    def clear_route_preview(self) -> None:
        self.preview_route.clear()
        self.preview_mode = None

    def toggle_pause(self) -> None:
        if self.speed_factor == 0:
            self.speed_factor = self.previous_speed_factor or 1
        else:
            self.previous_speed_factor = self.speed_factor
            self.speed_factor = 0

    def set_speed(self, factor: int) -> None:
        self.speed_factor = factor
        if factor > 0:
            self.previous_speed_factor = factor

    def reset_for_new_scenario(self) -> None:
        self.clear_selection()
        self.clear_route_preview()
        self.camera_offset_x = 0.0
        self.camera_offset_y = 0.0
        self.camera_zoom = 1.0
        self.speed_factor = 1
        self.previous_speed_factor = 1
        self.show_result_log_modal = False