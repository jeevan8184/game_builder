import pygame
import random

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 400
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

# Snake properties
SNAKE_SPEED = 10

# Set up the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Snake Game')

# Clock for controlling frame rate
clock = pygame.time.Clock()

# Font for displaying score
font = pygame.font.Font(None, 35)

def draw_grid():
    for x in range(0, SCREEN_WIDTH, GRID_SIZE):
        pygame.draw.line(screen, BLACK, (x, 0), (x, SCREEN_HEIGHT))
    for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
        pygame.draw.line(screen, BLACK, (0, y), (SCREEN_WIDTH, y))

def draw_snake(snake_body):
    for segment in snake_body:
        pygame.draw.rect(screen, GREEN, (segment[0] * GRID_SIZE, segment[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, BLACK, (segment[0] * GRID_SIZE, segment[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE), 1) # Border

def draw_food(food_pos):
    pygame.draw.rect(screen, RED, (food_pos[0] * GRID_SIZE, food_pos[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE))
    pygame.draw.rect(screen, BLACK, (food_pos[0] * GRID_SIZE, food_pos[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE), 1) # Border

def show_score(score):
    score_text = font.render(f'Score: {score}', True, BLACK)
    screen.blit(score_text, (10, 10))

def game_over_screen(score):
    screen.fill(WHITE)
    game_over_font = pygame.font.Font(None, 74)
    score_font = pygame.font.Font(None, 50)
    restart_font = pygame.font.Font(None, 30)

    game_over_text = game_over_font.render('Game Over', True, RED)
    score_display = score_font.render(f'Final Score: {score}', True, BLACK)
    restart_prompt = restart_font.render('Press R to Restart or Q to Quit', True, BLACK)

    game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/3))
    score_rect = score_display.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
    restart_rect = restart_prompt.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT*2/3))

    screen.blit(game_over_text, game_over_rect)
    screen.blit(score_display, score_rect)
    screen.blit(restart_prompt, restart_rect)
    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    pygame.quit()
                    quit()
                if event.key == pygame.K_r:
                    return

def main():
    snake_body = [[GRID_WIDTH // 2, GRID_HEIGHT // 2]]
    snake_direction = (1, 0)  # (dx, dy) - Right
    food_pos = [random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1)]
    score = 0
    game_over = False

    while not game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and snake_direction != (0, 1):
                    snake_direction = (0, -1)
                elif event.key == pygame.K_DOWN and snake_direction != (0, -1):
                    snake_direction = (0, 1)
                elif event.key == pygame.K_LEFT and snake_direction != (1, 0):
                    snake_direction = (-1, 0)
                elif event.key == pygame.K_RIGHT and snake_direction != (-1, 0):
                    snake_direction = (1, 0)

        # Move snake
        head_x, head_y = snake_body[0]
        new_head = [head_x + snake_direction[0], head_y + snake_direction[1]]

        # Check for collisions with walls
        if not (0 <= new_head[0] < GRID_WIDTH and 0 <= new_head[1] < GRID_HEIGHT):
            game_over = True

        # Check for collisions with self
        if new_head in snake_body:
            game_over = True

        if game_over:
            break

        snake_body.insert(0, new_head)

        # Check if food is eaten
        if new_head == food_pos:
            score += 1
            food_pos = [random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1)]
            # Ensure food doesn't spawn on the snake
            while food_pos in snake_body:
                food_pos = [random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1)]
        else:
            snake_body.pop()

        # Drawing
        screen.fill(WHITE)
        draw_grid()
        draw_snake(snake_body)
        draw_food(food_pos)
        show_score(score)

        # Update the display
        pygame.display.flip()

        # Control frame rate
        clock.tick(SNAKE_SPEED)

    if game_over:
        game_over_screen(score)
        main() # Restart the game

if __name__ == '__main__':
    main()
