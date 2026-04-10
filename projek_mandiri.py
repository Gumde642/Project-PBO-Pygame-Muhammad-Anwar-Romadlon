import pygame
import random

pygame.init()

def load_high_score():
    try:
        with open("highscore.txt", "r") as file:
            return int(file.read())
    except:
        return 0

def save_high_score(score):
    with open("highscore.txt", "w") as file:
        file.write(str(score))

WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Gravity Runner")

clock = pygame.time.Clock()

WHITE = (255,255,255)
BLUE = (0,0,255)
RED = (255,0,0)
BLACK = (0,0,0)
GRAY = (200,200,200)
BROWN = (139,69,19)

font = pygame.font.SysFont(None, 30)
big_font = pygame.font.SysFont(None, 60)

class GameObject:
    def __init__(self, x, y, w, h, color):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.color = color

    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.w, self.h))

class Player(GameObject):
    def __init__(self):
        super().__init__(100, 300, 40, 40, BLUE)
        self.gravity = 1
        self.vel_y = 0

    def flip(self):
        self.gravity *= -1

    def update(self):
        self.vel_y += self.gravity
        self.y += self.vel_y

        # batas bawah
        if self.gravity > 0 and self.y >= 300:
            self.y = 300
            self.vel_y = 0

        # batas atas
        if self.gravity < 0 and self.y <= 0:
            self.y = 0
            self.vel_y = 0

class Obstacle(GameObject):
    def __init__(self, speed):
        pos = random.choice(["atas","bawah"])
        y = 0 if pos == "atas" else 300

        size = random.randint(30, 60)
        super().__init__(800, y, size, size, RED)
        self.speed = speed

    def update(self):
        self.x -= self.speed

    def off(self):
        return self.x < -self.w

def draw_text(text, font, color, x, y):
    render = font.render(text, True, color)
    screen.blit(render, (x, y))

def game():
    player = Player()
    obstacles = []

    spawn_timer = 0
    spawn_delay = random.randint(40, 100)

    score = 0
    lives = 3
    speed = 6

    running = True
    while running:
        screen.fill(WHITE)

        pygame.draw.rect(screen, GRAY, (0, 0, WIDTH, HEIGHT // 2))
        pygame.draw.rect(screen, BROWN, (0, HEIGHT // 2, WIDTH, HEIGHT // 2))
        pygame.draw.line(screen, BLACK, (0, HEIGHT // 2), (WIDTH, HEIGHT // 2), 3)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    player.flip()

        player.update()

        spawn_timer += 1
        if spawn_timer > spawn_delay:
            obstacles.append(Obstacle(speed))

            if random.random() < 0.2:
                obstacles.append(Obstacle(speed))

            spawn_timer = 0
            spawn_delay = random.randint(30, max(50, 120 - score // 5))

        for obs in obstacles:
            obs.update()


        obstacles = [o for o in obstacles if not o.off()]

        for obs in obstacles[:]:
            if (player.x < obs.x + obs.w and
                player.x + player.w > obs.x and
                player.y < obs.y + obs.h and
                player.y + player.h > obs.y):

                lives -= 1
                obstacles.remove(obs)

                if lives <= 0:
                    return score

        score += 1
        if score % 250 == 0:
            speed += 1

        player.draw()
        for obs in obstacles:
            obs.draw()

        draw_text(f"Score: {score}", font, BLACK, 10, 10)
        draw_text(f"Lives: {lives}", font, BLACK, 10, 40)
        draw_text("SPACE = Flip Gravity", font, BLACK, 550, 10)

        pygame.display.update()
        clock.tick(60)

def menu():
    while True:
        screen.fill(WHITE)

        draw_text("GRAVITY RUNNER", big_font, BLACK, 200, 100)
        draw_text("Lane Bawah = Tanah", font, BLACK, 300, 170)
        draw_text("Lane Atas = Langit", font, BLACK, 300, 200)
        draw_text(f"High Score: {high_score}", font, BLACK, 300, 240)
        draw_text("ENTER = Mulai Game", font, BLACK, 270, 280)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return True

        pygame.display.update()

def game_over(score, high_score):
    if score > high_score:
        high_score = score
        save_high_score(high_score)

    while True:
        screen.fill(WHITE)

        draw_text("GAME OVER", big_font, RED, 260, 100)
        draw_text(f"Score: {score}", font, BLACK, 330, 180)
        draw_text(f"High Score: {high_score}", font, BLACK, 300, 220)
        draw_text("Press R to Restart", font, BLACK, 280, 260)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit", high_score
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return "restart", high_score

        pygame.display.update()

high_score = load_high_score()

running = True
while running:
    start = menu()
    if not start:
        break

    result = game()

    if result == "quit":
        break

    action, high_score = game_over(result, high_score)
    if action == "quit":
        break

pygame.quit()