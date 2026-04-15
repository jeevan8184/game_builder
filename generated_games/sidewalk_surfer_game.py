import pygame
import random
import sys

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (128, 128, 128)
YELLOW = (255, 255, 0)

# Game States
STATE_PLAYING = 0
STATE_PAUSED = 1
STATE_GAME_OVER = 2

# Player
PLAYER_WIDTH = 50
PLAYER_HEIGHT = 80
PLAYER_SPEED = 5

# Enemy
ENEMY_WIDTH = 40
ENEMY_HEIGHT = 60
ENEMY_SPEED_MIN = 3
ENEMY_SPEED_MAX = 8
ENEMY_SPAWN_RATE = 60 # frames

# Road
ROAD_WIDTH = 200
ROAD_COLOR = GRAY
LINE_WIDTH = 10
LINE_HEIGHT = 50
LINE_GAP = 70
LINE_COLOR = WHITE
LINE_SPEED = 5

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface([PLAYER_WIDTH, PLAYER_HEIGHT])
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 50

    def update(self):
        keys = pygame.key.get_pressed()
        # Ensure player stays within the road boundaries
        road_left_boundary = (SCREEN_WIDTH - ROAD_WIDTH) // 2
        road_right_boundary = SCREEN_WIDTH - road_left_boundary
        
        if keys[pygame.K_LEFT] and self.rect.left > road_left_boundary:
            self.rect.x -= PLAYER_SPEED
            # Clamp to the left boundary if it goes beyond
            if self.rect.left < road_left_boundary:
                self.rect.left = road_left_boundary
        if keys[pygame.K_RIGHT] and self.rect.right < road_right_boundary:
            self.rect.x += PLAYER_SPEED
            # Clamp to the right boundary if it goes beyond
            if self.rect.right > road_right_boundary:
                self.rect.right = road_right_boundary

class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface([ENEMY_WIDTH, ENEMY_HEIGHT])
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        
        # Ensure enemy spawns within the road boundaries
        road_left_boundary = (SCREEN_WIDTH - ROAD_WIDTH) // 2
        road_right_boundary = SCREEN_WIDTH - road_left_boundary
        
        # Calculate valid horizontal spawn range
        min_x = road_left_boundary + ENEMY_WIDTH // 2
        max_x = road_right_boundary - ENEMY_WIDTH // 2
        
        if min_x < max_x: # Ensure there's a valid range to spawn
            self.rect.x = random.randrange(min_x, max_x)
        else: # Fallback if road is too narrow for enemy
            self.rect.x = SCREEN_WIDTH // 2
            
        self.rect.y = random.randrange(-100, -self.rect.height)
        self.speed = random.randrange(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT + 10:
            self.kill()

class Road:
    def __init__(self):
        self.width = ROAD_WIDTH
        self.color = ROAD_COLOR
        self.line_width = LINE_WIDTH
        self.line_height = LINE_HEIGHT
        self.line_gap = LINE_GAP
        self.line_color = LINE_COLOR
        self.line_speed = LINE_SPEED
        self.lines = []
        self.generate_lines()

    def generate_lines(self):
        # Calculate the center x-coordinate for the road
        road_center_x = SCREEN_WIDTH // 2
        # Calculate the starting x-position for the lines to be centered within the road
        line_start_x = road_center_x - self.line_width // 2
        
        for i in range(0, SCREEN_HEIGHT, self.line_height + self.line_gap):
            self.lines.append(pygame.Rect(line_start_x, i, self.line_width, self.line_height))

    def update(self):
        for line in self.lines:
            line.y += self.line_speed
            if line.top > SCREEN_HEIGHT:
                # Reset line position to appear above the screen
                line.y = line.height * -1 - self.line_gap
        # Ensure lines are always sorted by their y-position for correct drawing order
        self.lines.sort(key=lambda r: r.y)

    def draw(self, screen):
        # Calculate road boundaries
        road_left = (SCREEN_WIDTH - self.width) // 2
        road_right = SCREEN_WIDTH - road_left
        # Draw the road background
        pygame.draw.rect(screen, self.color, (road_left, 0, self.width, SCREEN_HEIGHT))
        # Draw the dashed lines
        for line in self.lines:
            pygame.draw.rect(screen, self.line_color, line)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Sidewalk Surfer")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 74)
        self.small_font = pygame.font.Font(None, 36)
        self.running = True
        self.state = STATE_PLAYING
        self.score = 0
        self.player = Player()
        self.road = Road()
        self.enemies = pygame.sprite.Group()
        self.all_sprites = pygame.sprite.Group()
        self.all_sprites.add(self.player)
        self.enemy_spawn_counter = 0

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if self.state == STATE_PLAYING:
                    if event.key == pygame.K_SPACE:
                        self.state = STATE_PAUSED
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                elif self.state == STATE_PAUSED:
                    if event.key == pygame.K_SPACE:
                        self.state = STATE_PLAYING
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    # FIX: Added input handling for quitting from paused state
                    elif event.key == pygame.K_q:
                        self.running = False
                elif self.state == STATE_GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    if event.key == pygame.K_q:
                        self.running = False

    def spawn_enemy(self):
        self.enemy_spawn_counter += 1
        if self.enemy_spawn_counter >= ENEMY_SPAWN_RATE:
            enemy = Enemy()
            self.enemies.add(enemy)
            self.all_sprites.add(enemy)
            self.enemy_spawn_counter = 0

    def update(self):
        if self.state == STATE_PLAYING:
            self.player.update()
            self.road.update()
            self.spawn_enemy()
            self.enemies.update()

            # Collision detection
            if pygame.sprite.spritecollideany(self.player, self.enemies):
                self.state = STATE_GAME_OVER

            # Scoring
            self.score += 1

    def draw_playing(self):
        self.screen.fill(WHITE)
        self.road.draw(self.screen)
        self.all_sprites.draw(self.screen)

        # Draw score
        score_text = self.small_font.render(f"Score: {self.score // 10}", True, BLACK)
        self.screen.blit(score_text, (10, 10))

    def render_paused_screen(self):
        pause_text = self.font.render("PAUSED", True, BLACK)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(pause_text, pause_rect)

        resume_text = self.small_font.render("Press SPACE to Resume", True, BLACK)
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(resume_text, resume_rect)

        quit_text = self.small_font.render("Press Q to Quit", True, BLACK)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(quit_text, quit_rect)

    def render_game_over_screen(self):
        game_over_text = self.font.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(game_over_text, game_over_rect)

        final_score_text = self.small_font.render(f"Final Score: {self.score // 10}", True, BLACK)
        final_score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(final_score_text, final_score_rect)

        restart_text = self.small_font.render("Press R to Restart", True, BLACK)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3))
        self.screen.blit(restart_text, restart_rect)

        quit_text = self.small_font.render("Press Q to Quit", True, BLACK)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 5 // 6))
        self.screen.blit(quit_text, quit_rect)

    def reset_game(self):
        self.player = Player()
        self.road = Road()
        self.enemies.empty()
        self.all_sprites.empty()
        self.all_sprites.add(self.player)
        self.score = 0
        self.state = STATE_PLAYING
        self.enemy_spawn_counter = 0

    def run(self):
        while self.running:
            self.handle_input()
            self.update()

            if self.state == STATE_PLAYING:
                self.draw_playing()
            elif self.state == STATE_PAUSED:
                self.draw_playing() # Draw game elements in background
                self.render_paused_screen()
            elif self.state == STATE_GAME_OVER:
                self.screen.fill(WHITE) # Clear screen for game over message
                self.render_game_over_screen()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
