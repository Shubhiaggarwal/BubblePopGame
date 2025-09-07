import pygame, random, os

pygame.init()

WIDTH, HEIGHT = 500, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("3D Bubble Pop")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)

# Background stars
stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT)) for _ in range(100)]

# Colors
pastels = [(255,179,186),(255,223,186),(255,255,186),
           (186,255,201),(186,225,255),(201,186,255)]

# Particle class
class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        self.vx = random.uniform(-2,2)
        self.vy = random.uniform(-2,2)
        self.color = color
        self.life = 20
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

# Draw 3D bubble
def draw_3d_bubble(surface, x, y, radius, color):
    pygame.draw.circle(surface, color, (x, y), radius)
    shine_color = (255,255,255,120)
    shine = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
    pygame.draw.circle(shine, shine_color, (radius//2, radius//2), radius//2)
    surface.blit(shine, (x-radius, y-radius))

# Button helper
def draw_button(text, x, y, w, h, color, hover_color):
    mouse = pygame.mouse.get_pos()
    if x+w > mouse[0] > x and y+h > mouse[1] > y:
        pygame.draw.rect(screen, hover_color, (x, y, w, h))
    else:
        pygame.draw.rect(screen, color, (x, y, w, h))
    text_surf = font.render(text, True, (0,0,0))
    text_rect = text_surf.get_rect(center=(x+w//2, y+h//2))
    screen.blit(text_surf, text_rect)
    return pygame.Rect(x, y, w, h)

# Game loop
def game_loop():
    bubbles = []
    particles = []
    score = 0
    level = 1
    bubble_speed = 1.5
    spawn_delay = 30
    game_time = 60
    start_ticks = pygame.time.get_ticks()
    frame_count = 0
    running = True

    while running:
        clock.tick(60)
        frame_count += 1

        seconds_passed = (pygame.time.get_ticks()-start_ticks)/1000
        time_left = max(0, int(game_time - seconds_passed))
        if time_left <= 0:
            return score

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                for bubble in bubbles[:]:
                    bx, by, radius, color, speed = bubble
                    if (mx-bx)**2 + (my-by)**2 <= radius**2:
                        score += 1
                        for _ in range(10):
                            particles.append(Particle(bx, by, color))
                        bubbles.remove(bubble)
                        if score % 10 == 0:
                            level += 1
                            bubble_speed += 0.3
                            spawn_delay = max(10, spawn_delay-2)

        # Spawn bubbles
        if frame_count % spawn_delay == 0:
            x = random.randint(30, WIDTH-30)
            y = -30
            radius = random.randint(20, 40)
            color = random.choice(pastels)
            speed = bubble_speed + random.uniform(0, 1)
            bubbles.append([x, y, radius, color, speed])

        # Move bubbles
        for bubble in bubbles:
            bubble[1] += bubble[4]
        bubbles = [b for b in bubbles if b[1] - b[2] <= HEIGHT]

        # Update particles
        for p in particles[:]:
            p.update()
            if p.life <= 0: particles.remove(p)

        # Draw background
        screen.fill((10,10,30))
        for sx, sy in stars:
            pygame.draw.circle(screen,(255,255,255), (sx,sy), 1)

        # Draw bubbles
        for bubble in bubbles:
            draw_3d_bubble(screen, bubble[0], bubble[1], bubble[2], bubble[3])

        # Draw particles
        for p in particles:
            pygame.draw.circle(screen, p.color, (int(p.x), int(p.y)), 3)

        # HUD
        score_text = font.render(f"Score: {score}  Level: {level}", True, (255,255,255))
        timer_text = font.render(f"Time: {time_left}s", True, (255,255,255))
        screen.blit(score_text,(10,10))
        screen.blit(timer_text,(WIDTH-200,10))

        pygame.display.update()

# Menu
def menu_loop(final_score=None):
    menu = True
    while menu:
        screen.fill((30,30,50))
        for sx, sy in stars:
            pygame.draw.circle(screen,(255,255,255), (sx,sy), 1)

        if final_score is None:
            title = font.render("3D Bubble Pop", True, (255,255,255))
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 150))
            start_rect = draw_button("Start Game", 170, 300, 160, 50, (200,200,200), (150,150,255))
        else:
            over = font.render(f"Game Over! Score: {final_score}", True, (255,255,255))
            screen.blit(over, (WIDTH//2 - over.get_width()//2, 200))
            restart_rect = draw_button("Restart", 170, 300, 160, 50, (200,200,200), (150,255,150))
            quit_rect = draw_button("Quit", 170, 380, 160, 50, (200,200,200), (255,150,150))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if final_score is None and start_rect.collidepoint(event.pos):
                    return True
                elif final_score is not None:
                    if restart_rect.collidepoint(event.pos):
                        return True
                    elif quit_rect.collidepoint(event.pos):
                        pygame.quit()
                        exit()

        pygame.display.update()
        clock.tick(30)

# Main loop
while True:
    start = menu_loop()
    if start:
        score = game_loop()
        menu_loop(score)
