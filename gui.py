import sys
import time

import pygame

from algorithms import bfs, bidirectional, dfs, dls, iddfs, ucs
from movement import GRID_COLS, GRID_ROWS

TITLE = "AI Path Finder"
CELL_SIZE = 36
SIDEBAR_WIDTH = 280
GRID_WIDTH = GRID_COLS * CELL_SIZE
GRID_HEIGHT = GRID_ROWS * CELL_SIZE
WINDOW_WIDTH = GRID_WIDTH + SIDEBAR_WIDTH
WINDOW_HEIGHT = GRID_HEIGHT
FPS = 60
STEP_DELAY_SEC = 0.01

# Speed presets: (multiplier, delay_in_seconds)
SPEED_PRESETS = [
    ("0.1x", 0.1),     # 10x slower
    ("0.25x", 0.04),   # 4x slower
    ("0.5x", 0.02),    # 2x slower
    ("1x", 0.01),      # normal
    ("2x", 0.005),     # 2x faster
    ("3x", 0.0033),    # 3x faster
]

START = 1, 0      # Starting point (Source)
TARGET = 19, 18   # Destination point (Target)

# Modern color palette
COLORS = {
    "empty": (25, 28, 36),
    "wall": (52, 58, 70),
    "wall_border": (75, 85, 99),
    "frontier": (251, 191, 36),
    "frontier_alt": (96, 165, 250),
    "explored": (99, 102, 241),
    "path": (34, 197, 94),
    "start": (239, 68, 68),
    "target": (168, 85, 247),
    "sidebar_bg": (17, 24, 39),
    "sidebar_header": (30, 41, 59),
    "text_primary": (248, 250, 252),
    "text_secondary": (148, 163, 184),
    "text_highlight": (74, 222, 128),
    "accent": (59, 130, 246),
}


def build_walls():
    walls = set()
    col = GRID_COLS // 2
    start_row = GRID_ROWS // 2 - 7
    for r in range(start_row, start_row + 14):
        walls.add((r, col))
    walls.discard(START)
    walls.discard(TARGET)
    return walls


def draw_rounded_rect(screen, color, rect, radius=8):
    """Draw a rectangle with rounded corners"""
    pygame.draw.rect(screen, color, rect, border_radius=radius)


def draw_grid(screen, origin):
    origin_x, origin_y = origin
    # Slightly visible grid lines
    for r in range(GRID_ROWS + 1):
        y = origin_y + r * CELL_SIZE
        pygame.draw.line(
            screen,
            (40, 45, 55),
            (origin_x, y),
            (origin_x + GRID_WIDTH, y),
            1,
        )
    for c in range(GRID_COLS + 1):
        x = origin_x + c * CELL_SIZE
        pygame.draw.line(
            screen,
            (40, 45, 55),
            (x, origin_y),
            (x, origin_y + GRID_HEIGHT),
            1,
        )


def draw_cells(screen, walls, frontier, explored, path, origin, label_font, frontier_alt=None):
    origin_x, origin_y = origin
    screen.fill(COLORS["empty"])

    # Draw cells with rounded corners and padding
    padding = 2
    radius = 5

    for r, c in walls:
        rect = pygame.Rect(
            origin_x + c * CELL_SIZE + padding,
            origin_y + r * CELL_SIZE + padding,
            CELL_SIZE - 2 * padding,
            CELL_SIZE - 2 * padding,
        )
        draw_rounded_rect(screen, COLORS["wall"], rect, radius)
        # Add border for depth
        pygame.draw.rect(screen, COLORS["wall_border"], rect, 1, border_radius=radius)

    for r, c in explored:
        rect = pygame.Rect(
            origin_x + c * CELL_SIZE + padding,
            origin_y + r * CELL_SIZE + padding,
            CELL_SIZE - 2 * padding,
            CELL_SIZE - 2 * padding,
        )
        draw_rounded_rect(screen, COLORS["explored"], rect, radius)

    for r, c in frontier:
        rect = pygame.Rect(
            origin_x + c * CELL_SIZE + padding,
            origin_y + r * CELL_SIZE + padding,
            CELL_SIZE - 2 * padding,
            CELL_SIZE - 2 * padding,
        )
        draw_rounded_rect(screen, COLORS["frontier"], rect, radius)
        # Add glow effect
        pygame.draw.rect(screen, (255, 255, 255, 50), rect, 1, border_radius=radius)

    if frontier_alt:
        for r, c in frontier_alt:
            rect = pygame.Rect(
                origin_x + c * CELL_SIZE + padding,
                origin_y + r * CELL_SIZE + padding,
                CELL_SIZE - 2 * padding,
                CELL_SIZE - 2 * padding,
            )
            draw_rounded_rect(screen, COLORS["frontier_alt"], rect, radius)
            pygame.draw.rect(screen, (255, 255, 255, 50), rect, 1, border_radius=radius)

    for r, c in path:
        rect = pygame.Rect(
            origin_x + c * CELL_SIZE + padding,
            origin_y + r * CELL_SIZE + padding,
            CELL_SIZE - 2 * padding,
            CELL_SIZE - 2 * padding,
        )
        draw_rounded_rect(screen, COLORS["path"], rect, radius)
        # Thicker border for emphasis
        pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=radius)

    # Draw start and target with special styling
    for node, color, label in [(START, "start", "S"), (TARGET, "target", "T")]:
        r, c = node
        rect = pygame.Rect(
            origin_x + c * CELL_SIZE + padding,
            origin_y + r * CELL_SIZE + padding,
            CELL_SIZE - 2 * padding,
            CELL_SIZE - 2 * padding,
        )
        draw_rounded_rect(screen, COLORS[color], rect, radius)
        # Add bright border
        pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=radius)
        text_surface = label_font.render(label, True, (255, 255, 255))
        center = (rect.x + rect.width // 2, rect.y + rect.height // 2 + 2)
        text_rect = text_surface.get_rect(center=center)
        screen.blit(text_surface, text_rect)

    draw_grid(screen, origin)


def draw_sidebar(screen, font, algo_name, running, depth_limit, elapsed_sec, speed_index):
    sidebar_rect = pygame.Rect(0, 0, SIDEBAR_WIDTH, screen.get_height())
    pygame.draw.rect(screen, COLORS["sidebar_bg"], sidebar_rect)

    y = 20
    
    # Title header with background
    title_font = pygame.font.SysFont("segoe ui", 24, bold=True)
    title_surface = title_font.render("AI Path Finder", True, COLORS["text_primary"])
    title_rect = pygame.Rect(12, y, SIDEBAR_WIDTH - 24, 40)
    draw_rounded_rect(screen, COLORS["sidebar_header"], title_rect, 10)
    screen.blit(title_surface, (20, y + 8))
    y += 55

    # Status section
    status_font = pygame.font.SysFont("segoe ui", 16)
    speed_label, _ = SPEED_PRESETS[speed_index]
    info_items = [
        ("Algorithm", algo_name, COLORS["accent"]),
        ("Status", "Running" if running else "Idle", COLORS["path"] if running else COLORS["text_secondary"]),
        ("Time", f"{elapsed_sec:0.2f}s", COLORS["text_primary"]),
        ("Speed", speed_label, COLORS["text_primary"]),
        ("Max Depth", f"{depth_limit} (DLS / IDDFS)", COLORS["text_primary"]),
    ]
    
    for label, value, value_color in info_items:
        label_surface = status_font.render(label + ":", True, COLORS["text_secondary"])
        value_surface = status_font.render(value, True, value_color)
        screen.blit(label_surface, (20, y))
        screen.blit(value_surface, (20, y + 20))
        y += 50

    y += 10

    # Controls section with header
    section_font = pygame.font.SysFont("segoe ui", 14, bold=True)
    section_surface = section_font.render("CONTROLS", True, COLORS["text_secondary"])
    screen.blit(section_surface, (20, y))
    y += 25

    control_font = pygame.font.SysFont("consolas", 15)
    algo_items = [
        ("1", "BFS"),
        ("2", "DFS"),
        ("3", "UCS"),
        ("4", "DLS"),
        ("5", "IDDFS"),
        ("6", "Bidirectional"),
    ]

    for key, name in algo_items:
        is_selected = name == algo_name
        key_rect = pygame.Rect(20, y, 24, 20)
        draw_rounded_rect(screen, COLORS["accent"] if is_selected else COLORS["sidebar_header"], key_rect, 4)
        key_surface = control_font.render(key, True, COLORS["text_primary"])
        screen.blit(key_surface, (26, y + 2))
        
        name_color = COLORS["text_highlight"] if is_selected else COLORS["text_primary"]
        name_surface = control_font.render(name, True, name_color)
        screen.blit(name_surface, (50, y + 2))
        y += 26

    y += 10
    other_controls = [
        ("Space", "Run Algorithm"),
        ("[/]", "Adjust Depth"),
        ("+/-", "Adjust Speed"),
        ("R", "Reset Grid"),
        ("Esc", "Quit"),
    ]

    for key, action in other_controls:
        key_surface = control_font.render(key, True, COLORS["accent"])
        action_surface = control_font.render(action, True, COLORS["text_secondary"])
        screen.blit(key_surface, (20, y))
        screen.blit(action_surface, (80, y))
        y += 22


def draw_legend(screen, origin):
    """Draw the legend in the top right corner of the screen"""
    legend_items = [
        ("Source", COLORS["start"]),
        ("Destination", COLORS["target"]),
        ("Frontier", COLORS["frontier"]),
        ("Explored", COLORS["explored"]),
        ("Final Path", COLORS["path"]),
    ]
    
    # Calculate position for top right corner of the screen
    legend_width = 160
    legend_height = 30 + len(legend_items) * 30
    padding = 20
    
    # Position in top right of the entire screen window
    legend_x = screen.get_width() - legend_width - padding
    legend_y = padding
    
    # Draw semi-transparent background
    bg_rect = pygame.Rect(legend_x - 10, legend_y - 10, legend_width + 20, legend_height)
    bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
    bg_surface.fill((17, 24, 39, 230))  # Semi-transparent background
    draw_rounded_rect(bg_surface, (30, 41, 59, 230), pygame.Rect(0, 0, bg_rect.width, bg_rect.height), 10)
    screen.blit(bg_surface, (bg_rect.x, bg_rect.y))
    
    # Draw header
    header_font = pygame.font.SysFont("segoe ui", 14, bold=True)
    header_surface = header_font.render("LEGEND", True, COLORS["text_secondary"])
    screen.blit(header_surface, (legend_x, legend_y))
    
    y = legend_y + 25
    
    # Draw legend items
    legend_font = pygame.font.SysFont("segoe ui", 13)
    for label, color in legend_items:
        # Draw colored square
        legend_rect = pygame.Rect(legend_x, y, 18, 18)
        draw_rounded_rect(screen, color, legend_rect, 4)
        pygame.draw.rect(screen, (255, 255, 255, 100), legend_rect, 1, border_radius=4)
        
        # Draw label
        text_surface = legend_font.render(label, True, COLORS["text_primary"])
        screen.blit(text_surface, (legend_x + 26, y + 1))
        y += 30


def draw_credit(screen):
    """Draw credit text at bottom left of the screen"""
    credit_width = 220
    credit_height = 70
    padding = 20
    
    # Position at bottom left of the screen
    credit_x = padding
    credit_y = screen.get_height() - credit_height - padding
    
    # Draw semi-transparent background
    bg_rect = pygame.Rect(credit_x - 10, credit_y - 10, credit_width + 20, credit_height)
    bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
    bg_surface.fill((17, 24, 39, 220))  # Semi-transparent background
    draw_rounded_rect(bg_surface, (30, 41, 59, 220), pygame.Rect(0, 0, bg_rect.width, bg_rect.height), 10)
    screen.blit(bg_surface, (bg_rect.x, bg_rect.y))
    
    # Draw "Made By" text
    credit_font = pygame.font.SysFont("segoe ui", 12, bold=True)
    credit_text = "Made By"
    credit_surface = credit_font.render(credit_text, True, (180, 190, 200))
    screen.blit(credit_surface, (credit_x, credit_y))
    
    # Draw names in readable light gray
    name_font = pygame.font.SysFont("segoe ui", 12)
    name_text1 = "23P-0568_Muhammad-Hamza"
    name_surface1 = name_font.render(name_text1, True, (200, 210, 220))
    screen.blit(name_surface1, (credit_x, credit_y + 22))
    
    name_text2 = "23F-0773_Sadia-Arooj"
    name_surface2 = name_font.render(name_text2, True, (200, 210, 220))
    screen.blit(name_surface2, (credit_x, credit_y + 42))


def get_generator(algo_name, walls, depth_limit):
    if algo_name == "BFS":
        return bfs(START, TARGET, walls)
    if algo_name == "DFS":
        return dfs(START, TARGET, walls)
    if algo_name == "UCS":
        return ucs(START, TARGET, walls)
    if algo_name == "DLS":
        return dls(START, TARGET, walls, depth_limit)
    if algo_name == "IDDFS":
        return iddfs(START, TARGET, walls, depth_limit)
    return bidirectional(START, TARGET, walls)


def run_gui():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption(TITLE)
    try:
        hwnd = pygame.display.get_wm_info().get("window")
        if hwnd:
            import ctypes

            ctypes.windll.user32.ShowWindow(hwnd, 3)
    except Exception:
        pass
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("segoe ui", 18)
    label_font = pygame.font.SysFont("segoe ui", 20, bold=True)

    walls = build_walls()
    algo_name = "BFS"
    depth_limit = 20
    speed_index = 3  # Start at 1x (index 3 in SPEED_PRESETS)

    running = False
    run_algo = None
    frontier = set()
    explored = set()
    path = []
    frontier_alt = set()
    generator = None
    last_step_time = 0.0
    last_frame_time = time.time()
    elapsed_sec = 0.0

    def start_run(selected_algo):
        nonlocal running, run_algo, frontier, explored, path, frontier_alt
        nonlocal generator, last_step_time, elapsed_sec
        running = True
        frontier = set()
        explored = set()
        path = []
        frontier_alt = set()
        run_algo = selected_algo
        generator = get_generator(selected_algo, walls, depth_limit)
        last_step_time = 0.0
        elapsed_sec = 0.0

    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key in (pygame.K_LEFTBRACKET,):
                    depth_limit = max(depth_limit - 1, 1)
                elif event.key in (pygame.K_RIGHTBRACKET,):
                    depth_limit = min(depth_limit + 1, 99)
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    speed_index = min(speed_index + 1, len(SPEED_PRESETS) - 1)
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    speed_index = max(speed_index - 1, 0)
                if event.key == pygame.K_1:
                    algo_name = "BFS"
                elif event.key == pygame.K_2:
                    algo_name = "DFS"
                elif event.key == pygame.K_3:
                    algo_name = "UCS"
                elif event.key == pygame.K_4:
                    algo_name = "DLS"
                elif event.key == pygame.K_5:
                    algo_name = "IDDFS"
                elif event.key == pygame.K_6:
                    algo_name = "Bidirectional"
                elif event.key == pygame.K_r:
                    walls = build_walls()
                    running = False
                    frontier = set()
                    explored = set()
                    path = []
                    frontier_alt = set()
                    generator = None
                    elapsed_sec = 0.0
                    run_algo = None
                elif event.key == pygame.K_SPACE:
                    start_run(algo_name)

        now = time.time()
        delta_time = now - last_frame_time
        last_frame_time = now
        
        # Update elapsed time based on speed multiplier
        if running:
            speed_label, _ = SPEED_PRESETS[speed_index]
            speed_multiplier = float(speed_label.replace('x', ''))
            elapsed_sec += delta_time * speed_multiplier
        
        step_delay = SPEED_PRESETS[speed_index][1]  # Get current delay from speed preset
        if running and generator and (now - last_step_time) >= step_delay:
            last_step_time = now
            try:
                step = next(generator)
                active_algo = run_algo or algo_name
                if active_algo == "Bidirectional":
                    current, frontier, explored, maybe_path, frontier_alt = step
                else:
                    current, frontier, explored, maybe_path = step
                    frontier_alt = set()

                if maybe_path is not None:
                    path = maybe_path
                    running = False
                    run_algo = None
            except StopIteration:
                running = False
                run_algo = None

        grid_x = SIDEBAR_WIDTH + max((screen.get_width() - SIDEBAR_WIDTH - GRID_WIDTH) // 2, 0)
        grid_y = max((screen.get_height() - GRID_HEIGHT) // 2, 0)
        origin = (grid_x, grid_y)

        draw_cells(screen, walls, frontier, explored, path, origin, label_font, frontier_alt)
        draw_sidebar(screen, font, algo_name, running, depth_limit, elapsed_sec, speed_index)
        draw_legend(screen, origin)
        draw_credit(screen)
        pygame.display.flip()
