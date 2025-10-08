

import pygame
import math
from datetime import datetime
import os

# Initialiser Pygame og mixer (lyd)
pygame.init()
pygame.mixer.init()

# Vi definerer skærmindstillinger + farver er
WIDTH, HEIGHT = 800, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
WHITE = (255, 255, 255)
RED = (255, 0, 0)
YELLOW = (255, 220, 0)
ORANGE = (255, 170, 0)
BLACK = (0, 0, 0)
CENTER = (WIDTH // 2, HEIGHT // 2)  # centrum af uret
RADIUS = 260                        # radius for urskive


# Baggrundsbillede (Homer)

homer = pygame.image.load("homer2.jpg").convert()

# Skaler baggrunden til at passe vinduet
homer = pygame.transform.scale(homer, (WIDTH, HEIGHT))


# Lydfiler
# - Definerer forventede filer i rækkefølge

sound_files = [
    "trying.wav",
    "worse.wav",
    "brain_power.wav",
    "dammit.wav",
    "haha.wav",
    "krusty_laugh2.wav",
    "do_something.wav",
    "mistakes.wav",
    "bastard.wav",
    "that_didnt_work.wav",
    "ten_thousand_dollars.wav"
]

sounds = []
for s in sound_files:
    if os.path.exists(s):
        try:
            sounds.append(pygame.mixer.Sound(s))
        except pygame.error:
            # Hvis lydformatet ikke kan læses af mixer
            print(f"Kunne ikke indlæse lyd: {s}")


# Vi bygger en knap og dens font

font_label = pygame.font.SysFont("arial", 28, bold=True)  # til knaptekst
font_info = pygame.font.SysFont("arial", 22)              # til statuslinje

# Knap-struktur - rektangel 
button_width = 220
button_height = 70
button_rect = pygame.Rect(
    WIDTH // 2 - button_width // 2,
    HEIGHT - 120,
    button_width,
    button_height
)

def draw_button(hover=False):
    """
    'Prøv Lykken'-knappen.
    - hover=True giver en mørkere/orange farve for hover-effekt.
    - Tegner en lille skygge for 3D-effekt.
    """
    color = ORANGE if hover else YELLOW
    shadow_rect = button_rect.move(5, 5)  # skygge offset
    pygame.draw.rect(screen, (40, 40, 40), shadow_rect, border_radius=25)
    pygame.draw.rect(screen, color, button_rect, border_radius=25)
    text = font_label.render("Prøv Lykken", True, BLACK)
    screen.blit(text, text.get_rect(center=button_rect.center))


# Tal til uret (1-12)
font = pygame.font.SysFont("arial", 42, bold=True)

def draw_clock():
    """
    Tegner hele urscenen:
    - Baggrund med Homer
    - Semi-transparent skive
    - Minut/5-minut markeringer
    - Tal (1-12)
    - Time-, minut- og sekundviser
    """
    # Baggrund
    screen.blit(homer, (0, 0))

    # Halvgennemsigtig urskive-overlay (for at fremhæve uret)
    clock_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pygame.draw.circle(clock_surface, (0, 0, 0, 160), CENTER, RADIUS + 10)     # mørk ring
    pygame.draw.circle(clock_surface, (255, 255, 255, 40), CENTER, RADIUS, 2)  # lys outline
    screen.blit(clock_surface, (0, 0))

    # Markeringer for minutter og femminutter
    for i in range(60):
        angle = math.radians(i * 6)  # 360/60 = 6 grader per minut
        if i % 5 == 0:
            # Lange streger hver 5. minut
            start = (CENTER[0] + math.cos(angle) * (RADIUS - 20),
                     CENTER[1] - math.sin(angle) * (RADIUS - 20))
            end = (CENTER[0] + math.cos(angle) * RADIUS,
                   CENTER[1] - math.sin(angle) * RADIUS)
            pygame.draw.line(screen, WHITE, start, end, 3)
        else:
            # Korte streger for øvrige minutter
            start = (CENTER[0] + math.cos(angle) * (RADIUS - 10),
                     CENTER[1] - math.sin(angle) * (RADIUS - 10))
            end = (CENTER[0] + math.cos(angle) * RADIUS,
                   CENTER[1] - math.sin(angle) * RADIUS)
            pygame.draw.line(screen, WHITE, start, end, 1)

    # Tal 1-12 placeres 30 grader fra hinanden (360/12)
    for i in range(1, 13):
        angle = math.radians(90 - i * 30)  # 0° er til højre, derfor offset 90°
        text = font.render(str(i), True, WHITE)
        text_rect = text.get_rect(center=(
            CENTER[0] + math.cos(angle) * (RADIUS - 45),
            CENTER[1] - math.sin(angle) * (RADIUS - 45)
        ))
        screen.blit(text, text_rect)

    # Aktuel tid
    now = datetime.now()
    hour = now.hour % 12
    minute = now.minute
    second = now.second + now.microsecond / 1_000_000  # glidende sekund

    # Timeviser (30° pr. time, 0.5° pr. minut)
    hour_angle = math.radians(90 - ((hour * 30) + (minute * 0.5)))
    hour_end = (CENTER[0] + math.cos(hour_angle) * (RADIUS * 0.5),
                CENTER[1] - math.sin(hour_angle) * (RADIUS * 0.5))
    pygame.draw.line(screen, WHITE, CENTER, hour_end, 6)

    # Minutviser (6° pr. minut, 0.1° pr. sekund)
    minute_angle = math.radians(90 - ((minute * 6) + (second * 0.1)))
    minute_end = (CENTER[0] + math.cos(minute_angle) * (RADIUS * 0.75),
                  CENTER[1] - math.sin(minute_angle) * (RADIUS * 0.75))
    pygame.draw.line(screen, WHITE, CENTER, minute_end, 4)

    # Sekundviser (6° pr. sekund)
    second_angle = math.radians(90 - (second * 6))
    second_end = (CENTER[0] + math.cos(second_angle) * (RADIUS * 0.85),
                  CENTER[1] - math.sin(second_angle) * (RADIUS * 0.85))
    pygame.draw.line(screen, RED, CENTER, second_end, 2)

    # Centerknap
    pygame.draw.circle(screen, WHITE, CENTER, 5)


# Hoved-loop styring
running = True
clock = pygame.time.Clock()  
current_sound = 0            # indeks til næste lyd i rækken

while running:
    # Musens position og hover-tilstand for knap
    mouse_pos = pygame.mouse.get_pos()
    hover = button_rect.collidepoint(mouse_pos)

    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if hover and sounds:
                sounds[current_sound].play()          # afspil lyden
                current_sound = (current_sound + 1) % len(sounds)  # rul videre

    # Tegn scene: ur og knap
    draw_clock()
    draw_button(hover)
    pygame.display.flip()
    clock.tick(60)
pygame.quit()

