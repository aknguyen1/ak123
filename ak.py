import pygame, random, sys

# ------------- Config -------------
WIDTH, HEIGHT = 400, 600
GROUND_H = 100
PIPE_GAP = 150
PIPE_SPEED = 3
SPAWN_MS = 1300
GRAVITY = 0.32
FLAP_VY = -6.5
BIRD_X = 90
FPS = 60
FONT_NAME = "arial"

# ------------- Init -------------
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy (Pygame)")
clock = pygame.time.Clock()
font_big = pygame.font.SysFont(FONT_NAME, 48, bold=True)
font_med = pygame.font.SysFont(FONT_NAME, 28, bold=True)
font_small = pygame.font.SysFont(FONT_NAME, 20)

def draw_text(text, fnt, color, x, y, center=True):
    s = fnt.render(text, True, color)
    r = s.get_rect(center=(x, y)) if center else s.get_rect(topleft=(x, y))
    screen.blit(s, r)

def make_pipe_pair():
    # randomize a top pipe height and compute bottom
    min_top = 50
    max_top = HEIGHT - GROUND_H - PIPE_GAP - 50
    top_h = random.randint(min_top, max_top)
    top_rect = pygame.Rect(WIDTH, 0, 60, top_h)
    bot_rect = pygame.Rect(WIDTH, top_h + PIPE_GAP, 60, HEIGHT - GROUND_H - (top_h + PIPE_GAP))
    # "scorable" flag: True until the bird passes the pipe pair
    return {"top": top_rect, "bot": bot_rect, "scorable": True}

def reset_game():
    bird = pygame.Rect(BIRD_X, HEIGHT // 2 - 15, 34, 24)
    vy = 0
    pipes = []
    score = 0
    running = False  # wait for first flap
    return bird, vy, pipes, score, running

bird, vy, pipes, score, running = reset_game()
ground_rect = pygame.Rect(0, HEIGHT - GROUND_H, WIDTH, GROUND_H)
SPAWN = pygame.USEREVENT + 1
pygame.time.set_timer(SPAWN, SPAWN_MS)

def draw_scene():
    # sky
    screen.fill((135, 206, 235))
    # distant clouds (simple circles)
    for cx, cy, r in [(60, 80, 18), (85, 85, 22), (110, 78, 18),
                      (300, 60, 16), (320, 65, 20), (343, 60, 16)]:
        pygame.draw.circle(screen, (255, 255, 255), (cx, cy), r)

    # pipes
    for p in pipes:
        pygame.draw.rect(screen, (0, 180, 0), p["top"], border_radius=6)
        pygame.draw.rect(screen, (0, 150, 0), p["top"].inflate(0, -8), border_radius=6)
        pygame.draw.rect(screen, (0, 180, 0), p["bot"], border_radius=6)
        pygame.draw.rect(screen, (0, 150, 0), p["bot"].inflate(0, -8), border_radius=6)

    # bird (little rounded rectangle + eye)
    pygame.draw.rect(screen, (255, 220, 0), bird, border_radius=8)
    pygame.draw.circle(screen, (0, 0, 0), (bird.centerx + 8, bird.centery - 4), 3)

    # ground
    pygame.draw.rect(screen, (222, 184, 135), ground_rect)
    for i in range(0, WIDTH, 20):
        pygame.draw.rect(screen, (205, 170, 125), (i, HEIGHT - GROUND_H + 20, 10, 8))

    # score
    draw_text(str(score), font_big, (255, 255, 255), WIDTH // 2, 60)

def collided():
    if bird.colliderect(ground_rect):
        return True
    for p in pipes:
        if bird.colliderect(p["top"]) or bird.colliderect(p["bot"]):
            return True
    return False

def update_score():
    global score
    for p in pipes:
        # mark score when bird passes the pipe pair center
        px = p["top"].x + p["top"].width
        if p["scorable"] and px < bird.x:
            score += 1
            p["scorable"] = False

def game_over_screen():
    draw_text("Game Over", font_big, (255, 255, 255), WIDTH // 2, HEIGHT // 2 - 40)
    draw_text(f"Score: {score}", font_med, (255, 255, 255), WIDTH // 2, HEIGHT // 2 + 5)
    draw_text("Press SPACE to restart", font_small, (255, 255, 255), WIDTH // 2, HEIGHT // 2 + 40)

dead = False

# ------------- Main Loop -------------
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()
            if event.key == pygame.K_SPACE:
                if not running and not dead:
                    running = True
                    vy = FLAP_VY
                elif running and not dead:
                    vy = FLAP_VY
                elif dead:
                    # restart
                    bird, vy, pipes, score, running = reset_game()
                    dead = False
        if event.type == SPAWN and running and not dead:
            pipes.append(make_pipe_pair())

    if running and not dead:
        # physics
        vy += GRAVITY
        bird.y += int(vy)

        # move pipes
        for p in pipes:
            p["top"].x -= PIPE_SPEED
            p["bot"].x -= PIPE_SPEED

        # remove offscreen pipes
        pipes = [p for p in pipes if p["top"].right > -5]

        # scoring
        update_score()

        # collisions
        if collided() or bird.top < -50:
            dead = True
            running = False

    # draw
    draw_scene()

    if not running and not dead:
        draw_text("Press SPACE to start", font_small, (255, 255, 255), WIDTH // 2, HEIGHT // 2 + 20)

    if dead:
        game_over_screen()

    pygame.display.flip()
    clock.tick(FPS)
