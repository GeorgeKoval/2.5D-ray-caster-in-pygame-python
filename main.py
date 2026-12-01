import math
import pygame
from maze import *

WIDTH = 1800
HEIGHT = 1000
FOV = 120
DETAIL = 1
SPEED = 150
MOUSE = False
SENSITIVITY = 0.0025
LOOK_SENSITIVITY = 0.6
MAX_LOOK = HEIGHT * 0.85
WALL_THICKNESS = 10
WALL_HEIGHT = 150
SKY_COLOR = (10, 10, 10)
GROUND_COLOR = (40, 40, 40)
FOG_COLOR = (10, 10, 10)
FOG_DISTANCE = 700
FOG_ENABLED = True
MAP_SCALE = 0.25
PLAYER_RADIUS = 10
SPRITE_WORLD_HEIGHT = 100

walls = make_maze(5,100)


def point_segment_distance(point, a, b):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    length_squared = dx * dx + dy * dy

    if length_squared == 0:
        return math.hypot(point[0] - a[0], point[1] - a[1])

    t = ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / length_squared
    t = max(0, min(1, t))
    nearest_x = a[0] + t * dx
    nearest_y = a[1] + t * dy

    return math.hypot(point[0] - nearest_x, point[1] - nearest_y)


wall_polygons = []

for wall in walls:
    points = wall[:-1]
    color = wall[-1]

    if len(points) == 2:
        edges = [(points[0], points[1])]
    else:
        edges = [(points[index], points[(index + 1) % len(points)]) for index in range(len(points))]

    for a, b in edges:
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        length = math.hypot(dx, dy)

        if length == 0:
            continue

        offset_x = -dy * WALL_THICKNESS / (2 * length)
        offset_y = dx * WALL_THICKNESS / (2 * length)
        polygon = [(a[0] + offset_x, a[1] + offset_y), (b[0] + offset_x, b[1] + offset_y), (b[0] - offset_x, b[1] - offset_y), (a[0] - offset_x, a[1] - offset_y)]
        wall_polygons.append((polygon, color))


ray_segments = []

for polygon, color in wall_polygons:
    for index in range(len(polygon)):
        a = polygon[index]
        b = polygon[(index + 1) % len(polygon)]
        ray_segments.append((a[0], a[1], b[0] - a[0], b[1] - a[1], color))


def is_blocked(x, y):
    for polygon, _color in wall_polygons:
        for index in range(len(polygon)):
            a = polygon[index]
            b = polygon[(index + 1) % len(polygon)]

            if point_segment_distance((x, y), a, b) < PLAYER_RADIUS:
                return True

    return False


def draw_map(surface, player_x, player_y, angle):
    map_rect = pygame.Rect(12, 12, 250, 190)
    pygame.draw.rect(surface, (20, 20, 20), map_rect)
    previous_clip = surface.get_clip()
    surface.set_clip(map_rect)

    def map_point(point):
        screen_x = map_rect.centerx + (point[0] - player_x) * MAP_SCALE
        screen_y = map_rect.centery - (point[1] - player_y) * MAP_SCALE
        return int(screen_x), int(screen_y)

    for polygon, color in wall_polygons:
        pygame.draw.polygon(surface, color, [map_point(point) for point in polygon])

    player_pos = map_rect.center
    facing_pos = (player_pos[0] + math.cos(angle) * 25, player_pos[1] - math.sin(angle) * 25)
    pygame.draw.line(surface, (255, 70, 70), player_pos, facing_pos, 2)
    pygame.draw.circle(surface, (255, 70, 70), player_pos, 5)
    surface.set_clip(previous_clip)
    pygame.draw.rect(surface, (180, 180, 180), map_rect, 1)


class Billboard:
    def __init__(self, position, image):
        self.position = position
        self.image = image

    def render(self, surface):
        dx = self.position[0] - player_x
        dy = self.position[1] - player_y
        depth = dx * math.cos(player_angle) + dy * math.sin(player_angle)
        lateral = -dx * math.sin(player_angle) + dy * math.cos(player_angle)

        if depth <= 1:
            return

        center_x = WIDTH / 2 + projection * lateral / depth
        sprite_height = max(1, int(projection * SPRITE_WORLD_HEIGHT / depth))
        sprite_width = max(1, int(sprite_height * self.image.get_width() / self.image.get_height()))
        scaled_image = pygame.transform.smoothscale(self.image, (sprite_width, sprite_height))
        left = int(center_x - sprite_width / 2)
        top = int(horizon + projection * SPRITE_WORLD_HEIGHT / (2 * depth) - sprite_height)
        screen_left = max(0, left)
        screen_right = min(WIDTH, left + sprite_width)

        for screen_x in range(screen_left, screen_right):
            if depth < zbuffer[screen_x]:
                source_x = screen_x - left
                surface.blit(scaled_image, (screen_x, top), pygame.Rect(source_x, 0, 1, sprite_height))


pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
billboards = [Billboard((20, 20), pygame.image.load("img_1.png").convert_alpha())]
pygame.display.set_caption("Game")
clock = pygame.time.Clock()
pygame.event.set_grab(MOUSE)
pygame.mouse.set_visible(not MOUSE)

player_x = 0.0
player_y = 0.0
player_angle = math.pi / 2
look_pitch = 0.0
show_map = True
running = True
fov_radians = math.radians(FOV)
projection = (WIDTH / 2) / math.tan(fov_radians / 2)
ordered_ray_segments = []
wall_order_dirty = True

while running:
    try:
        with open("test.txt", encoding="utf-8") as file:
            x_text, y_text = file.read().split()
            billboards[0].position = (int(x_text), int(y_text))
    except (OSError, ValueError):
        pass

    dt = min(clock.tick(60) / 1000.0, 0.05)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_m:
                show_map = not show_map
        elif event.type == pygame.MOUSEMOTION and MOUSE:
            player_angle += event.rel[0] * SENSITIVITY
            look_pitch -= event.rel[1] * (LOOK_SENSITIVITY * 2)
            look_pitch = max(-MAX_LOOK, min(MAX_LOOK, look_pitch))
        elif event.type == pygame.WINDOWFOCUSGAINED and MOUSE:
            pygame.event.set_grab(True)
            pygame.mouse.set_visible(False)
        elif event.type == pygame.WINDOWFOCUSLOST and MOUSE:
            pygame.event.set_grab(False)
            pygame.mouse.set_visible(True)

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        player_angle -= 2 * dt
    if keys[pygame.K_RIGHT]:
        player_angle += 2 * dt
    if keys[pygame.K_PAGEUP]:
        look_pitch += 180 * dt
    if keys[pygame.K_PAGEDOWN]:
        look_pitch -= 180 * dt

    look_pitch = max(-MAX_LOOK, min(MAX_LOOK, look_pitch))
    forward = 0
    sideways = 0

    if keys[pygame.K_w] or keys[pygame.K_UP]:
        forward += 1
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        forward -= 1
    if keys[pygame.K_d]:
        sideways += 1
    if keys[pygame.K_a]:
        sideways -= 1

    move_length = math.hypot(forward, sideways)

    if move_length > 0:
        forward /= move_length
        sideways /= move_length
        move_x = SPEED * dt * (math.cos(player_angle) * forward - math.sin(player_angle) * sideways)
        move_y = SPEED * dt * (math.sin(player_angle) * forward + math.cos(player_angle) * sideways)

        if not is_blocked(player_x + move_x, player_y):
            player_x += move_x
            wall_order_dirty = True
        if not is_blocked(player_x, player_y + move_y):
            player_y += move_y
            wall_order_dirty = True

    if wall_order_dirty:
        ordered_ray_segments = []

        for segment_index, segment in enumerate(ray_segments):
            ax, ay, segment_x, segment_y, _color = segment
            minimum_distance = point_segment_distance((player_x, player_y), (ax, ay), (ax + segment_x, ay + segment_y))
            ordered_ray_segments.append((minimum_distance, segment_index, segment))

        ordered_ray_segments.sort(key=lambda item: item[0])
        wall_order_dirty = False

    horizon = HEIGHT // 2 + int(look_pitch)
    ground_start = max(0, min(HEIGHT, horizon))
    screen.fill(SKY_COLOR)

    for y in range(ground_start, HEIGHT):
        distance = (projection * (WALL_HEIGHT / 2)) / max(1, y - horizon)
        if FOG_ENABLED:
            fog_amount = min(1, distance / FOG_DISTANCE) if FOG_DISTANCE > 0 else 1
        else:
            fog_amount = 0

        ground_shade = tuple(int(GROUND_COLOR[channel] * (1 - fog_amount) + FOG_COLOR[channel] * fog_amount) for channel in range(3))
        pygame.draw.line(screen, ground_shade, (0, y), (WIDTH - 1, y))

    zbuffer = [float("inf")] * WIDTH

    for x in range(0, WIDTH, max(1, DETAIL)):
        sample_x = x + DETAIL / 2
        ray_offset = math.atan((sample_x - WIDTH / 2) / projection)
        ray_angle = player_angle + ray_offset
        direction_x = math.cos(ray_angle)
        direction_y = math.sin(ray_angle)
        closest_distance = float("inf")
        closest_color = (255, 255, 255)
        closest_segment_index = len(ray_segments)

        for minimum_distance, segment_index, segment in ordered_ray_segments:
            if minimum_distance > closest_distance:
                break

            ax, ay, segment_x, segment_y, color = segment
            denominator = direction_x * segment_y - direction_y * segment_x

            if abs(denominator) < 1e-9:
                continue

            offset_x = ax - player_x
            offset_y = ay - player_y
            distance = (offset_x * segment_y - offset_y * segment_x) / denominator
            along_segment = (offset_x * direction_y - offset_y * direction_x) / denominator

            if distance >= 0 and 0 <= along_segment <= 1:
                if distance < closest_distance or (distance == closest_distance and segment_index < closest_segment_index):
                    closest_distance = distance
                    closest_color = color
                    closest_segment_index = segment_index

        if closest_distance == float("inf"):
            continue

        corrected_distance = max(1, closest_distance * math.cos(ray_offset))

        for screen_x in range(x, min(WIDTH, x + max(1, DETAIL))):
            zbuffer[screen_x] = corrected_distance

        wall_height = min(HEIGHT * 2, int(projection * WALL_HEIGHT / corrected_distance))
        wall_top = horizon - wall_height // 2

        if FOG_ENABLED:
            if FOG_DISTANCE > 0:
                fog_amount = min(1, corrected_distance / FOG_DISTANCE)
            else:
                fog_amount = 1
        else:
            fog_amount = 0

        shaded_color = tuple(int(closest_color[channel] * (1 - fog_amount) + FOG_COLOR[channel] * fog_amount) for channel in range(3))
        pygame.draw.rect(screen, shaded_color, (x, wall_top, max(1, DETAIL), wall_height))

    for billboard in billboards:
        billboard.render(screen)

    if show_map:
        draw_map(screen, player_x, player_y, player_angle)

    pygame.display.flip()

pygame.quit()
