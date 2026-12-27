import json
import os

import pygame

SEA_COLOR = (26, 34, 46)
LINE_COLOR = (205, 205, 200)
BORDER_COLOR = (0, 0, 0)

# Colors for up to 6 players
PLAYER_COLORS = [
    (150, 72, 68),    # Red
    (88, 124, 82),    # Green
    (70, 98, 140),    # Blue
    (176, 150, 84),   # Yellow
    (124, 86, 128),   # Magenta
    (78, 134, 136)    # Cyan
]
CIRCLE_RADIUS = 17

# World map shapes, one entry per node (made by build_territories.py)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "territories.json"), encoding="utf-8") as f:
    WORLD = json.load(f)

_cache = {"key": None, "surface": None}
_fonts = {}


def map_size(width):
    """Window size that fits the world map at the given width."""
    return width, round(width * WORLD["height"] / WORLD["width"])


def place_nodes(map_node_list, screen_width):
    """Put every node's circle on its real location."""
    scale = screen_width / WORLD["width"]
    for node in map_node_list:
        territory = WORLD["territories"][node.num]
        node.name = territory["name"]
        node.x_coord = round(territory["circle"][0] * scale)
        node.y_coord = round(territory["circle"][1] * scale)


def draw_world(screen, map_node_list):
    """Draw the countries, each in its owner's color.

    The picture is kept and only redrawn when a territory changes hands."""
    size = screen.get_size()
    key = (size, tuple(node.owner for node in map_node_list))
    if _cache["key"] != key:
        # Draw at double size and shrink, which gives smooth edges
        big = pygame.Surface((size[0] * 2, size[1] * 2))
        big.fill(SEA_COLOR)
        scale = big.get_width() / WORLD["width"]

        def points(ring):
            return [(x * scale, y * scale) for x, y in ring]

        for node in map_node_list:
            fill = PLAYER_COLORS[node.owner % len(PLAYER_COLORS)]
            for poly in WORLD["territories"][node.num]["polygons"]:
                pygame.draw.polygon(big, fill, points(poly["outer"]))
                for hole in poly["holes"]:      # lakes
                    pygame.draw.polygon(big, SEA_COLOR, points(hole))
        for node in map_node_list:
            for poly in WORLD["territories"][node.num]["polygons"]:
                pygame.draw.lines(big, BORDER_COLOR, True, points(poly["outer"]), 4)
        _cache["surface"] = pygame.transform.smoothscale(big, size)
        _cache["key"] = key
    screen.blit(_cache["surface"], (0, 0))


def draw_link(screen, start, end):
    """Light line with a dark edge, so it shows up on every color."""
    pygame.draw.line(screen, (0, 0, 0), start, end, 6)
    pygame.draw.line(screen, LINE_COLOR, start, end, 2)


def draw_map(screen, map_node_list, players):
    if "main" not in _fonts:
        _fonts["main"] = pygame.font.SysFont(None, 26)
    font = _fonts["main"]

    draw_world(screen, map_node_list)

    # Draw connection lines, each one once
    for node in map_node_list:
        start = (node.x_coord, node.y_coord)
        for conn_idx in node.connect_list:
            other = map_node_list[conn_idx]
            end = (other.x_coord, other.y_coord)
            if {node.num, conn_idx} == {0, 29}:
                # Alaska - Kamchatka goes off the edge of the map and round the back
                edge = 0 if node.num == 0 else screen.get_width()
                draw_link(screen, start, (edge, start[1]))
            elif node.num < conn_idx:
                draw_link(screen, start, end)

    # Draw player circles and numbers (on top of lines)
    for node in map_node_list:
        color = PLAYER_COLORS[node.owner % len(PLAYER_COLORS)]
        center = (node.x_coord, node.y_coord)
        pygame.draw.circle(screen, LINE_COLOR, center, CIRCLE_RADIUS + 3)
        pygame.draw.circle(screen, (0, 0, 0), center, CIRCLE_RADIUS + 1)
        pygame.draw.circle(screen, color, center, CIRCLE_RADIUS)
        # node.num for now; use node.troops once troops are placed
        text = font.render(str(node.num), True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=center))


class MapNode:
    def __init__(self):
        self.num = 0
        self.name = ""
        self.connect_list = []
        self.continent = 0
        self.sprite_coords = []
        self.owner = 0
        self.troops = 0
        self.x_coord = 0
        self.y_coord = 0
