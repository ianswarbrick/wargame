import pygame

def draw_map(screen, map_node_list, players):
    # Define colors for up to 6 players
    player_colors = [
        (255, 0, 0),    # Red
        (0, 255, 0),    # Green
        (0, 0, 255),    # Blue
        (255, 255, 0),  # Yellow
        (255, 0, 255),  # Magenta
        (0, 255, 255)   # Cyan
    ]
    # Define colors for continents (high contrast)
    continent_colors = [
        (0, 0, 128),    # North America - Navy
        (128, 0, 0),    # South America - Maroon
        (0, 128, 0),    # Europe - Dark Green
        (128, 128, 0),  # Africa - Olive
        (0, 128, 128),  # Asia - Teal
        (128, 0, 128)   # Australia - Purple
    ]
    circle_radius = 40  # Large enough for 3 digits
    square_size = 100   # Larger than circle
    font = pygame.font.SysFont(None, 36)
    ii = 0
    # Draw continent squares first
    for node in map_node_list:
        x = node.x_coord
        y = node.y_coord
        continent_color = continent_colors[node.continent % len(continent_colors)]
        square_rect = pygame.Rect(x - square_size//2, y - square_size//2, square_size, square_size)
        pygame.draw.rect(screen, continent_color, square_rect)
        pygame.draw.rect(screen, (0,0,0), square_rect, 2)  # Outline
    # Draw connection lines (on top of squares)
    for idx, node in enumerate(map_node_list):
        x1 = node.x_coord
        y1 = node.y_coord
        for conn_idx in node.connect_list:
            x2 = map_node_list[conn_idx].x_coord
            y2 = map_node_list[conn_idx].y_coord
            pygame.draw.line(screen, (255,255,255), (x1, y1), (x2, y2), 3)
    # Draw player circles and numbers (on top of lines)
    for node in map_node_list:
        color = player_colors[node.owner % len(player_colors)]
        x = node.x_coord
        y = node.y_coord
        pygame.draw.circle(screen, color, (x, y), circle_radius)
        pygame.draw.circle(screen, (0,0,0), (x, y), circle_radius, 2)  # Outline
        troop_text = font.render(str(ii), True, (0,0,0))
        ii += 1
        # troop_text = font.render(str(node.troops), True, (0,0,0))
        text_rect = troop_text.get_rect(center=(x, y))
        screen.blit(troop_text, text_rect)



class MapNode:
    def __init__(self):
        self.num = 0
        self.connect_list = []
        self.continent = 0
        self.sprite_coords = []
        self.owner = 0
        self.troops = 0
        self.x_coord = 0
        self.y_coord = 0




