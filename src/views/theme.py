import pygame

WINDOW_SIZE = (1280, 720)
FPS = 60

BG_COLOR = (20, 24, 30)
PANEL_BG = (30, 35, 44)
BORDER_COLOR = (60, 68, 82)
TEXT_COLOR = (235, 240, 245)
MUTED_TEXT = (150, 160, 175)
ACCENT_COLOR = (65, 145, 230)
SUCCESS_COLOR = (60, 185, 110)
ERROR_COLOR = (220, 75, 75)

# Colores de Grafos
GM_EDGE_COLOR = (95, 105, 120)
GM_ENTRY_COLOR = (230, 140, 50)
GM_EXIT_COLOR = (210, 60, 60)

GE_ROAD_COLOR = (130, 195, 255)
GE_BRIDGE_COLOR = (240, 200, 80)
GE_BRIDGE_BROKEN = (220, 70, 70)
MST_COLOR = (70, 220, 140)

BASE_COLOR = (70, 160, 255)
TOWER_BUILT_COLOR = (60, 210, 120)
TOWER_CANDIDATE_COLOR = (110, 125, 145)
HELIPORT_COLOR = (190, 110, 240)
TRANSIT_COLOR = (180, 190, 205)


class Fonts:
    def __init__(self) -> None:
        self.title = pygame.font.SysFont("segoeui", 24, bold=True)
        self.subtitle = pygame.font.SysFont("segoeui", 16, bold=True)
        self.body = pygame.font.SysFont("segoeui", 14)
        self.small = pygame.font.SysFont("segoeui", 12)