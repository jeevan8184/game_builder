import pygame
import random
import sys

pygame.init()

SCREEN_WIDTH = 600
SCREEN_HEIGHT = 400
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
FPS = 10

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
GRAY = (128, 128, 128)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class Snake:
    def __init__(self):
        self.initial_length = 3
        self.length = self.initial_length
        self.body = [
            (GRID_WIDTH // 2, GRID_HEIGHT // 2),
            (GRID_WIDTH // 2 - 1, GRID_HEIGHT // 2),
            (GRID_WIDTH // 2 - 2, GRID_HEIGHT // 2),
        ]
        self.direction = RIGHT
        self.color = GREEN

    def change_direction(self, new_direction):
        if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
            self.direction = new_direction

    def move(self):
        head_x, head_y = self.body[0]
        move_x, move_y = self.direction

        new_head = (
            (head_x + move_x) % GRID_WIDTH,
            (head_y + move_y) % GRID_HEIGHT,
        )

        if new_head in self.body[1:]:
            return False

        self.body.insert(0, new_head)

        if len(self.body) > self.length:
            self.body.pop()

        return True

    def grow(self):
        self.length += 1

    def draw(self, surface):
        for segment in self.body:
            rect = pygame.Rect(
                segment[0] * GRID_SIZE,
                segment[1] * GRID_SIZE,
                GRID_SIZE,
                GRID_SIZE,
            )
            pygame.draw.rect(surface, self.color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)

    def reset(self):
        self.__init__()


class Food:
    def __init__(self):
        self.color = RED
        self.randomize_position()

    def randomize_position(self):
        self.position = (
            random.randint(0, GRID_WIDTH - 1),
            random.randint(0, GRID_HEIGHT - 1),
        )

    def draw(self, surface):
        rect = pygame.Rect(
            self.position[0] * GRID_SIZE,
            self.position[1] * GRID_SIZE,
            GRID_SIZE,
            GRID_SIZE,
        )
        pygame.draw.rect(surface, self.color, rect)
        pygame.draw.rect(surface, BLACK, rect, 1)


def draw_grid(surface):
    for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
        pygame.draw.line(surface, GRAY, (0, y), (SCREEN_WIDTH, y))
    for x in range(0, SCREEN_WIDTH, GRID_SIZE):
        pygame.draw.line(surface, GRAY, (x, 0), (x, SCREEN_HEIGHT))


def display_score(surface, score, font, x, y):
    text = font.render(f"Score: {score}", True, WHITE)
    surface.blit(text, (x, y))


def display_high_score(surface, high_score, font, x, y):
    text = font.render(f"High Score: {high_score}", True, WHITE)
    surface.blit(text, (x, y))


def game_over_screen(surface, score, high_score, font):
    surface.fill(BLACK)

    texts = [
        ("Game Over", RED, SCREEN_HEIGHT // 3),
        (f"Your Score: {score}", WHITE, SCREEN_HEIGHT // 2),
        (f"High Score: {high_score}", WHITE, SCREEN_HEIGHT // 2 + 40),
        ("Press SPACE to Restart or ESC to Quit", WHITE, SCREEN_HEIGHT * 2 // 3),
    ]

    for text, color, y in texts:
        render = font.render(text, True, color)
        rect = render.get_rect(center=(SCREEN_WIDTH // 2, y))
        surface.blit(render, rect)

    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()


def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Snake Game")

    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)

    high_score = 0

    while True:
        snake = Snake()
        food = Food()
        score = 0
        running = True

        while food.position in snake.body:
            food.randomize_position()

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key in [pygame.K_UP, pygame.K_w]:
                        snake.change_direction(UP)
                    elif event.key in [pygame.K_DOWN, pygame.K_s]:
                        snake.change_direction(DOWN)
                    elif event.key in [pygame.K_LEFT, pygame.K_a]:
                        snake.change_direction(LEFT)
                    elif event.key in [pygame.K_RIGHT, pygame.K_d]:
                        snake.change_direction(RIGHT)

            if not snake.move():
                running = False

            if snake.body[0] == food.position:
                snake.grow()
                score += 10
                food.randomize_position()

            screen.fill(BLACK)
            draw_grid(screen)
            snake.draw(screen)
            food.draw(screen)

            display_score(screen, score, font, 10, 10)
            display_high_score(screen, high_score, font, SCREEN_WIDTH - 200, 10)

            pygame.display.flip()
            clock.tick(FPS + score // 5)

        high_score = max(high_score, score)

        if not game_over_screen(screen, score, high_score, font):
            break


if __name__ == "__main__":
    main()

