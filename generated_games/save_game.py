import pygame
import sys
import random
from enum import Enum, auto

# -------------------------- Constants --------------------------
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

PLAYER_SPEED = 5
BULLET_SPEED = 7
ENEMY_SPEED = 2
ENEMY_SPAWN_RATE = 30  # frames between spawns

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# -------------------------- Game States --------------------------
class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    GAMEOVER = auto()

# -------------------------- Entities --------------------------
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 40))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.rect.midbottom = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 10)
        self.speed = PLAYER_SPEED

    def update(self, dx, dy):
        self.rect.x += dx * self.speed
        self.rect.y += dy * self.speed
        
        # Keep within screen using proper clamping
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((5, 10))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed = BULLET_SPEED

    def update(self):
        self.rect.y -= self.speed
        if self.rect.bottom < 0:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.size = random.randint(30, 50)
        self.image = pygame.Surface((self.size, self.size))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.size)
        self.rect.y = random.randint(-100, -40)
        self.speed = ENEMY_SPEED + random.random() * 2

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

# -------------------------- Game Class --------------------------
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Simple Shooter")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 36)
        self.state = GameState.MENU
        self.score = 0
        self.enemy_timer = 0
        self.all_sprites = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.player = None

    def reset(self):
        self.all_sprites.empty()
        self.bullets.empty()
        self.enemies.empty()
        self.score = 0
        self.enemy_timer = 0
        self.player = Player()
        self.all_sprites.add(self.player)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU and event.key == pygame.K_SPACE:
                    self.state = GameState.PLAYING
                    self.reset()
                elif self.state == GameState.GAMEOVER and event.key == pygame.K_r:
                    self.state = GameState.MENU
                elif self.state == GameState.PLAYING and event.key == pygame.K_SPACE:
                    bullet = Bullet(self.player.rect.centerx, self.player.rect.top)
                    self.all_sprites.add(bullet)
                    self.bullets.add(bullet)

    def update(self):
        if self.state != GameState.PLAYING:
            return

        # Player movement
        keys = pygame.key.get_pressed()
        dx = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]
        dy = keys[pygame.K_DOWN] - keys[pygame.K_UP]
        self.player.update(dx, dy)

        # Update bullets and enemies
        self.bullets.update()
        self.enemies.update()

        # Spawn enemies
        self.enemy_timer += 1
        if self.enemy_timer >= ENEMY_SPAWN_RATE:
            self.enemy_timer = 0
            enemy = Enemy()
            self.all_sprites.add(enemy)
            self.enemies.add(enemy)

        # Bullet-enemy collisions
        hits = pygame.sprite.groupcollide(self.enemies, self.bullets, True, True)
        for _ in hits:
            self.score += 10

        # Player-enemy collisions
        if pygame.sprite.spritecollideany(self.player, self.enemies):
            self.state = GameState.GAMEOVER

    def draw(self):
        self.screen.fill(BLACK)
        if self.state == GameState.MENU:
            title = self.font.render("Simple Shooter", True, WHITE)
            prompt = self.font.render("Press SPACE to Start", True, WHITE)
            self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//3))
            self.screen.blit(prompt, (SCREEN_WIDTH//2 - prompt.get_width()//2, SCREEN_HEIGHT//2))
        elif self.state == GameState.PLAYING:
            self.all_sprites.draw(self.screen)
            score_surf = self.font.render(f"Score: {self.score}", True, WHITE)
            self.screen.blit(score_surf, (10, 10))
        elif self.state == GameState.GAMEOVER:
            over = self.font.render("Game Over", True, RED)
            score_surf = self.font.render(f"Final Score: {self.score}", True, WHITE)
            prompt = self.font.render("Press R to Return to Menu", True, WHITE)
            self.screen.blit(over, (SCREEN_WIDTH//2 - over.get_width()//2, SCREEN_HEIGHT//3))
            self.screen.blit(score_surf, (SCREEN_WIDTH//2 - score_surf.get_width()//2, SCREEN_HEIGHT//2))
            self.screen.blit(prompt, (SCREEN_WIDTH//2 - prompt.get_width()//2, SCREEN_HEIGHT//2 + 40))
        pygame.display.flip()

    def run(self):
        while True:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()

if __name__ == "__main__":
    Game().run()
