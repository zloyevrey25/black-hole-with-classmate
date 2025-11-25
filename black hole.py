import pygame
import math
import sys

pygame.init()

WIDTH, HEIGHT = 600, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Черная дыра")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (210, 38, 14)
GRAY = (207, 207, 207)
LIGHT_ORANGE = (255, 222, 177)
SLIDER_GRAY = (200, 200, 200)
SLIDER_BLUE = (100, 150, 255)

M0 = 1.0
r_bh0 = 0.37 * M0
N = 14
x_start = [1.7] * N
y_start = [i * 1.6 / (N - 1) for i in range(N)]

rings = [
    {'r': 1.6, 'color': GRAY, 'width': 21, 'alpha': 0.14},
    {'r': 1.13, 'color': LIGHT_ORANGE, 'width': 15, 'alpha': 0.21},
    {'r': 0.73, 'color': LIGHT_ORANGE, 'width': 9, 'alpha': 0.30},
]

SCALE = 150
CENTER_X = WIDTH // 2
CENTER_Y = HEIGHT // 2 - 25

slider_rect = pygame.Rect(100, HEIGHT - 40, WIDTH - 200, 20)
slider_handle_rect = pygame.Rect(0, 0, 15, 30)
slider_min = 0.5
slider_max = 2.0
slider_value = M0

animation_progress = 0
max_animation_frames = 40
animation_speed = 1
is_animating = True
is_paused = False

def to_screen_coords(x, y):
    return CENTER_X + int(x * SCALE), CENTER_Y - int(y * SCALE)

def draw_ring(center, radius, color, width, alpha):
    radius_px = int(radius * SCALE)
    surface = pygame.Surface((radius_px * 2 + width, radius_px * 2 + width), pygame.SRCALPHA)
    pygame.draw.circle(surface, (*color, int(255 * alpha)), (radius_px + width // 2, radius_px + width // 2), radius_px, width)
    screen.blit(surface, (center[0] - radius_px - width // 2, center[1] - radius_px - width // 2))

def geodesic(x0, y0, M, t):
    r0 = math.sqrt(x0 * x0 + y0 * y0)
    if r0 < 0.001:
        return 0, 0
    x = x0 * (1 - t)
    y = y0 * (1 - t)
    r = math.sqrt(x * x + y * y)
    if r > 0.001:
        angle = math.atan2(y, x)
        bend = (4 * M) / (r + 0.4)
        new_angle = angle + bend * (1 - r / r0)
        x = r * math.cos(new_angle)
        y = r * math.sin(new_angle)
    return x, y

def get_light_color(xs0, ys0, x_final, y_final, current_r_bh):
    r_final = math.sqrt(x_final * x_final + y_final * y_final)
    r0 = math.sqrt(xs0 * xs0 + ys0 * ys0)
    if r_final < current_r_bh:
        return BLACK
    dist_from_start = math.sqrt((x_final - xs0) ** 2 + (y_final - ys0) ** 2)
    if dist_from_start < 0.1:
        return WHITE
    else:
        return (255, 140, 0)

def draw_slider():
    pygame.draw.rect(screen, SLIDER_GRAY, slider_rect, border_radius=10)
    slider_range = slider_max - slider_min
    handle_x = slider_rect.left + int((slider_value - slider_min) / slider_range * slider_rect.width)
    slider_handle_rect.center = (handle_x, slider_rect.centery)
    pygame.draw.rect(screen, SLIDER_BLUE, slider_handle_rect, border_radius=7)
    font = pygame.font.SysFont(None, 24)
    text = font.render(f"Масса чёрной дыры: {slider_value:.2f}", True, WHITE)
    screen.blit(text, (slider_rect.centerx - text.get_width() // 2, slider_rect.top - 25))

def handle_slider_event(pos):
    global slider_value
    if slider_rect.collidepoint(pos):
        relative_x = pos[0] - slider_rect.left
        slider_value = slider_min + (relative_x / slider_rect.width) * (slider_max - slider_min)
        slider_value = max(slider_min, min(slider_max, slider_value))

def draw_scene():
    screen.fill(WHITE)
    center_screen = (CENTER_X, CENTER_Y)
    for ring in rings:
        draw_ring(center_screen, ring['r'], ring['color'], ring['width'], ring['alpha'])
    current_r_bh = 0.37 * slider_value
    progress = min(1.0, animation_progress / max_animation_frames)
    for i in range(N):
        xs0, ys0 = x_start[i], y_start[i]
        r0 = math.sqrt(xs0 * xs0 + ys0 * ys0)
        max_t = 1 - current_r_bh / r0
        points = []
        for j in range(100):
            t = (j / 99) * progress * max_t
            x, y = geodesic(xs0, ys0, slider_value, t)
            points.append(to_screen_coords(x, y))
        if len(points) > 1:
            x_final, y_final = (points[-1][0] - CENTER_X) / SCALE, (CENTER_Y - points[-1][1]) / SCALE
            color = get_light_color(xs0, ys0, x_final, y_final, current_r_bh)
            pygame.draw.lines(screen, color, False, points, 2)
    bh_radius = int(current_r_bh * SCALE)
    pygame.draw.circle(screen, BLACK, center_screen, bh_radius)
    draw_slider()
    pygame.display.flip()

clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                handle_slider_event(event.pos)
        elif event.type == pygame.MOUSEMOTION:
            if event.buttons[0]:
                handle_slider_event(event.pos)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                animation_progress = 0
                is_animating = True
            elif event.key == pygame.K_SPACE:
                is_paused = not is_paused
            elif event.key == pygame.K_n:
                from random import uniform
                x_start = [uniform(1.2, 2.0) for _ in range(N)]
                y_start = [uniform(-0.8, 0.8) for _ in range(N)]
                animation_progress = 0
                is_animating = True
    if not is_paused and is_animating:
        animation_progress += animation_speed
        if animation_progress >= max_animation_frames:
            is_animating = False
    draw_scene()
    clock.tick(60)

pygame.quit()
sys.exit()
