import pygame
import random
import sys

# --- Constants ---
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 700
GRID_SIZE = 20
TILE_WIDTH = SCREEN_WIDTH // GRID_SIZE
TILE_HEIGHT = (SCREEN_HEIGHT - 100) // GRID_SIZE # Reserve space for UI

# Maze dimensions (in grid units)
MAZE_WIDTH = 28
MAZE_HEIGHT = 31

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
PINK = (255, 182, 193)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
GHOST_FRIGHTENED_COLOR = (0, 0, 200)
GHOST_FRIGHTENED_FLASH_COLOR = (255, 255, 255)
GHOST_EYES_COLOR = (0, 0, 0)
FRUIT_COLORS = [
    (255, 0, 0),      # Cherry
    (255, 182, 193),  # Strawberry
    (255, 165, 0),    # Orange
    (255, 0, 0),      # Apple (same as cherry for simplicity)
    (0, 255, 0),      # Melon
    (0, 255, 255),    # Galaxian
    (255, 255, 0),    # Bell
    (255, 255, 255)   # Key
]

# Game States
START_SCREEN = 0
RUNNING = 1
PAUSED = 2
GAME_OVER = 3
LEVEL_COMPLETE = 4

# Movement Directions
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
STOP = (0, 0)

# Entity Speeds (pixels per second)
PACMAN_SPEED = 80.0
GHOST_NORMAL_SPEED = 60.0
GHOST_FRIGHTENED_SPEED = 40.0
GHOST_EYES_SPEED = 100.0

# Power-up Durations
POWER_PELLET_DURATION = 8000 # milliseconds
FRUIT_DISPLAY_DURATION = 5000 # milliseconds
LEVEL_COMPLETE_TRANSITION_DURATION = 2000 # milliseconds

# Scoring
DOT_SCORE = 10
POWER_PELLET_SCORE = 50
GHOST_EAT_SCORES = [200, 400, 800, 1600] # Scores for consecutive ghosts eaten
FRUIT_SCORES = [100, 300, 500, 700, 1000, 2000, 3000, 5000]

# Maze Layout (0: Wall, 1: Path, 2: Dot, 3: Power Pellet, 4: Ghost House Wall, 5: Ghost House Path)
MAZE_LAYOUT = [
    "0000000000000000000000000000",
    "0222222222222022222222222220",
    "0200002000002020000020000020",
    "0200002000002020000020000020",
    "0200002000002020000020000020",
    "0222222222222222222222222220",
    "0200002002000000002002000020",
    "0200002002000000002002000020",
    "0222222002220000222002222220",
    "0000002002004444400200000000",
    "0000002002004000400200000000",
    "0000002002004000400200000000",
    "0000002002222000222000000000",
    "0000002002000000002000000000",
    "0000002002000000002000000000",
    "0000002002222222222000000000",
    "0000002002000000002000000000",
    "0000002002000000002000000000",
    "0222222222200000002222222220",
    "0200002000002020000020000020",
    "0200002000002020000020000020",
    "0200002222222222222222200020",
    "0200002002000000002002000020",
    "0200002002000000002002000020",
    "0222222002220000222002222220",
    "0000002002004000400200000000",
    "0000002002004000400200000000",
    "0000002002222000222000000000",
    "0000002002000000002000000000",
    "0000002002000000002000000000",
    "0222222222222222222222222220",
    "0000000000000000000000000000"
]

# --- Game Classes ---

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface([GRID_SIZE, GRID_SIZE])
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.rect.topleft = (x * GRID_SIZE, y * GRID_SIZE)
        self.grid_x = x
        self.grid_y = y
        self.direction = STOP
        self.next_direction = STOP
        self.speed = PACMAN_SPEED
        self.lives = 3
        self.score = 0
        self.mouth_open = True
        self.mouth_timer = 0
        self.mouth_speed = 100 # milliseconds per mouth state change

    def update(self, walls, dt):
        # Mouth animation
        self.mouth_timer += dt
        if self.mouth_timer >= self.mouth_speed:
            self.mouth_open = not self.mouth_open
            self.mouth_timer = 0
        if self.mouth_open:
            self.image.fill(YELLOW)
        else:
            self.image.fill((255, 230, 0)) # Slightly closed mouth color

        # Movement
        current_grid_x = int(self.rect.x / GRID_SIZE)
        current_grid_y = int(self.rect.y / GRID_SIZE)

        # Check if at an intersection (aligned with grid)
        is_intersection = (self.rect.x % GRID_SIZE == 0 and self.rect.y % GRID_SIZE == 0)

        if is_intersection:
            # Try to change direction if a new direction is set
            if self.next_direction != STOP:
                # Check if the next direction is valid (not into a wall)
                can_change = True
                test_rect = self.rect.copy()
                test_rect.x += self.next_direction[0] * GRID_SIZE
                test_rect.y += self.next_direction[1] * GRID_SIZE

                for wall in walls:
                    if test_rect.colliderect(wall.rect):
                        can_change = False
                        break

                if can_change:
                    self.direction = self.next_direction
                    self.next_direction = STOP # Clear the next direction

            # If current direction leads to a wall, stop
            if self.direction != STOP:
                test_rect = self.rect.copy()
                test_rect.x += self.direction[0] * GRID_SIZE
                test_rect.y += self.direction[1] * GRID_SIZE
                for wall in walls:
                    if test_rect.colliderect(wall.rect):
                        self.direction = STOP
                        break

        # Calculate movement for this frame
        # dt is in ms, speed is pixels/sec. Convert dt to seconds.
        move_x = self.direction[0] * self.speed * (dt / 1000.0)
        move_y = self.direction[1] * self.speed * (dt / 1000.0)

        # Check for wall collision in the intended direction of movement
        next_rect = self.rect.copy()
        next_rect.x += move_x
        next_rect.y += move_y

        collided_with_wall = False
        for wall in walls:
            if next_rect.colliderect(wall.rect):
                collided_with_wall = True
                break

        if not collided_with_wall:
            self.rect.x = next_rect.x
            self.rect.y = next_rect.y
            self.grid_x = int(self.rect.x / GRID_SIZE)
            self.grid_y = int(self.rect.y / GRID_SIZE)
        else:
            # If collision, stop movement in this direction
            self.direction = STOP

        # Tunnel wrap-around
        if self.grid_x < 0:
            self.rect.x = (MAZE_WIDTH - 1) * GRID_SIZE
            self.grid_x = MAZE_WIDTH - 1
        elif self.grid_x >= MAZE_WIDTH:
            self.rect.x = 0
            self.grid_x = 0

    def change_direction(self, direction):
        # Store the desired direction, it will be applied at the next intersection
        self.next_direction = direction

    def get_grid_pos(self):
        return (self.grid_x, self.grid_y)

class Ghost(pygame.sprite.Sprite):
    def __init__(self, x, y, color, ai_type, ghost_house_pos):
        super().__init__()
        self.image = pygame.Surface([GRID_SIZE, GRID_SIZE])
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.topleft = (x * GRID_SIZE, y * GRID_SIZE)
        self.grid_x = x
        self.grid_y = y
        self.color = color
        self.original_color = color
        self.ai_type = ai_type
        self.direction = STOP
        self.speed = GHOST_NORMAL_SPEED
        self.state = "normal" # normal, frightened, eyes
        self.frightened_timer = 0
        self.ghost_house_pos = ghost_house_pos
        self.respawn_pos = ghost_house_pos # Where to go when in 'eyes' state
        self.target_pos = (x, y) # For AI

    def update(self, player_pos, player_direction, blinky_grid_pos, walls, dt):
        # State management (frightened timer)
        if self.state == "frightened":
            self.frightened_timer -= dt
            if self.frightened_timer <= 0:
                self.state = "normal"
                self.speed = GHOST_NORMAL_SPEED
                self.image.fill(self.original_color)
            else:
                # Flashing effect
                flash_interval = 500 # milliseconds
                if (self.frightened_timer // flash_interval) % 2 == 0:
                    self.image.fill(GHOST_FRIGHTENED_FLASH_COLOR)
                else:
                    self.image.fill(GHOST_FRIGHTENED_COLOR)

        # Movement logic
        current_grid_x = int(self.rect.x / GRID_SIZE)
        current_grid_y = int(self.rect.y / GRID_SIZE)
        is_intersection = (self.rect.x % GRID_SIZE == 0 and self.rect.y % GRID_SIZE == 0)

        if is_intersection:
            self.grid_x = current_grid_x
            self.grid_y = current_grid_y

            # Determine target position based on AI
            if self.state == "normal":
                self.target_pos = self.get_target_pos(player_pos, player_direction, blinky_grid_pos, self.ai_type)
            elif self.state == "frightened":
                # Move randomly
                possible_directions = self.get_possible_directions(walls)
                if possible_directions:
                    # Avoid reversing direction if possible
                    if self.direction != STOP and len(possible_directions) > 1:
                        possible_directions = [d for d in possible_directions if d != (-self.direction[0], -self.direction[1])]
                    if possible_directions: # If still options after removing reverse
                        self.direction = random.choice(possible_directions)
                    else: # If only reverse was possible, take it
                        self.direction = random.choice(self.get_possible_directions(walls)) # Re-get all to include reverse
                else:
                    self.direction = STOP # Should not happen in a valid maze
            elif self.state == "eyes":
                self.target_pos = self.respawn_pos
                self.speed = GHOST_EYES_SPEED # Faster when in eyes mode

            # If not in frightened mode, calculate best direction towards target
            if self.state != "frightened":
                best_direction = self.choose_direction(walls, self.target_pos)
                if best_direction:
                    self.direction = best_direction
                else:
                    self.direction = STOP # Stuck

            # Prevent moving into walls (check one grid step ahead)
            if self.direction != STOP:
                next_step_x = current_grid_x + self.direction[0]
                next_step_y = current_grid_y + self.direction[1]
                is_wall_ahead = False
                for wall in walls:
                    wall_gx, wall_gy = wall.rect.x // GRID_SIZE, wall.rect.y // GRID_SIZE
                    if (next_step_x, next_step_y) == (wall_gx, wall_gy):
                        is_wall_ahead = True
                        break
                if is_wall_ahead:
                    self.direction = STOP # Stop if next grid cell is a wall

        # Calculate movement for this frame
        # dt is in ms, speed is pixels/sec. Convert dt to seconds.
        move_x = self.direction[0] * self.speed * (dt / 1000.0)
        move_y = self.direction[1] * self.speed * (dt / 1000.0)

        # Check for wall collision in the intended direction of movement
        next_rect = self.rect.copy()
        next_rect.x += move_x
        next_rect.y += move_y

        collided_with_wall = False
        for wall in walls:
            if next_rect.colliderect(wall.rect):
                collided_with_wall = True
                break

        if not collided_with_wall:
            self.rect.x = next_rect.x
            self.rect.y = next_rect.y
            self.grid_x = int(self.rect.x / GRID_SIZE)
            self.grid_y = int(self.rect.y / GRID_SIZE)
        else:
            # If collision, stop movement in this direction
            self.direction = STOP

        # Tunnel wrap-around
        if self.grid_x < 0:
            self.rect.x = (MAZE_WIDTH - 1) * GRID_SIZE
            self.grid_x = MAZE_WIDTH - 1
        elif self.grid_x >= MAZE_WIDTH:
            self.rect.x = 0
            self.grid_x = 0

        # Update grid position after movement
        self.grid_x = int(self.rect.x / GRID_SIZE)
        self.grid_y = int(self.rect.y / GRID_SIZE)

        # If in 'eyes' state and reached respawn, switch back to normal
        if self.state == "eyes" and (self.grid_x, self.grid_y) == self.respawn_pos:
            self.state = "normal"
            self.speed = GHOST_NORMAL_SPEED
            self.image.fill(self.original_color)

    def get_target_pos(self, player_pos, player_direction, blinky_grid_pos, ai_type):
        px, py = player_pos
        gx, gy = self.grid_x, self.grid_y

        if ai_type == "blinky": # Chaser
            return (px, py)
        elif ai_type == "pinky": # Ambusher
            # Target 4 tiles ahead of Pac-Man in his direction
            target_x = px + player_direction[0] * 4
            target_y = py + player_direction[1] * 4
            return (target_x, target_y)
        elif ai_type == "inky": # Fickle
            # Target position is 2 tiles in front of Pac-Man, then reflected from Blinky's position
            pacman_lookahead_x = px + player_direction[0] * 2
            pacman_lookahead_y = py + player_direction[1] * 2

            # Calculate reflection point
            # Vector from Blinky to Pac-Man's lookahead
            vec_bx_to_lookahead_x = pacman_lookahead_x - blinky_grid_pos[0]
            vec_bx_to_lookahead_y = pacman_lookahead_y - blinky_grid_pos[1]

            # Reflected point is Blinky's position + the vector
            target_x = blinky_grid_pos[0] + vec_bx_to_lookahead_x
            target_y = blinky_grid_pos[1] + vec_bx_to_lookahead_y

            return (target_x, target_y)
        elif ai_type == "clyde": # Stalker
            # Target Pac-Man when far, retreat to corner when close
            distance_to_player = ((gx - px)**2 + (gy - py)**2)**0.5
            if distance_to_player < 8: # Arbitrary "close" distance
                return (0, TILE_HEIGHT) # Retreat to bottom-left corner (example)
            else:
                return (px, py)
        return (px, py) # Default

    def get_possible_directions(self, walls):
        possible = []
        current_x, current_y = self.grid_x, self.grid_y

        for dx, dy in [UP, DOWN, LEFT, RIGHT]:
            next_x, next_y = current_x + dx, current_y + dy

            # Check maze boundaries
            if 0 <= next_x < MAZE_WIDTH and 0 <= next_y < MAZE_HEIGHT:
                # Check for walls
                is_wall = False
                for wall in walls:
                    wall_gx, wall_gy = wall.rect.x // GRID_SIZE, wall.rect.y // GRID_SIZE
                    if (next_x, next_y) == (wall_gx, wall_gy):
                        is_wall = True
                        break
                if not is_wall:
                    possible.append((dx, dy))
        return possible

    def choose_direction(self, walls, target_pos):
        current_x, current_y = self.grid_x, self.grid_y
        tx, ty = target_pos

        # Find the direction that minimizes distance to target
        best_dist = float('inf')
        best_dir = STOP

        possible_dirs = self.get_possible_directions(walls)

        # If currently moving, and not at an intersection, continue in current direction if possible
        if self.direction != STOP and not (self.rect.x % GRID_SIZE == 0 and self.rect.y % GRID_SIZE == 0):
            # Check if current direction is still valid
            is_wall_in_current_dir = False
            for wall in walls:
                wall_gx, wall_gy = wall.rect.x // GRID_SIZE, wall.rect.y // GRID_SIZE
                if (current_x + self.direction[0], current_y + self.direction[1]) == (wall_gx, wall_gy):
                    is_wall_in_current_dir = True
                    break
            if not is_wall_in_current_dir and self.direction in possible_dirs:
                return self.direction # Continue in current direction

        # Evaluate possible directions
        for dx, dy in possible_dirs:
            # Avoid reversing direction if possible, unless it's the only option
            if self.direction != STOP and (dx, dy) == (-self.direction[0], -self.direction[1]) and len(possible_dirs) > 1:
                continue

            next_x, next_y = current_x + dx, current_y + dy

            # Calculate distance to target
            dist = ((next_x - tx)**2 + (next_y - ty)**2)**0.5

            if dist < best_dist:
                best_dist = dist
                best_dir = (dx, dy)

        # If no direction found (e.g., stuck), return STOP
        if best_dir == STOP:
            # If we are stuck, try to reverse if possible
            if self.direction != STOP and (-self.direction[0], -self.direction[1]) in possible_dirs:
                return (-self.direction[0], -self.direction[1])
            else:
                return STOP # Truly stuck

        return best_dir

    def set_frightened(self, duration):
        self.state = "frightened"
        self.frightened_timer = duration
        self.speed = GHOST_FRIGHTENED_SPEED
        self.image.fill(GHOST_FRIGHTENED_COLOR)
        # Reverse direction when frightened
        if self.direction != STOP:
            self.direction = (-self.direction[0], -self.direction[1])

    def set_eyes(self):
        self.state = "eyes"
        self.speed = GHOST_EYES_SPEED
        self.image.fill(GHOST_EYES_COLOR) # Just eyes
        # Direction will be set by AI to move towards respawn

    def get_grid_pos(self):
        return (self.grid_x, self.grid_y)

class Wall(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface([GRID_SIZE, GRID_SIZE])
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.topleft = (x * GRID_SIZE, y * GRID_SIZE)

class Dot(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface([GRID_SIZE // 4, GRID_SIZE // 4])
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.rect.center = (x * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2)

class PowerPellet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface([GRID_SIZE // 2, GRID_SIZE // 2])
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.rect.center = (x * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2)
        self.flashing = True
        self.flash_timer = 0
        self.flash_speed = 200 # ms

    def update(self, dt):
        self.flash_timer += dt
        if self.flash_timer >= self.flash_speed:
            self.flashing = not self.flashing
            self.flash_timer = 0
        if self.flashing:
            self.image.fill(WHITE)
        else:
            self.image.fill(BLACK)

class Fruit(pygame.sprite.Sprite):
    def __init__(self, x, y, fruit_type):
        super().__init__()
        self.image = pygame.Surface([GRID_SIZE, GRID_SIZE])
        self.image.fill(FRUIT_COLORS[fruit_type])
        self.rect = self.image.get_rect()
        self.rect.center = (x * GRID_SIZE + GRID_SIZE // 2, y * GRID_SIZE + GRID_SIZE // 2)
        self.fruit_type = fruit_type
        self.display_timer = FRUIT_DISPLAY_DURATION # Timer for how long fruit stays visible

    def update(self, dt):
        self.display_timer -= dt
        if self.display_timer <= 0:
            self.kill() # Remove from sprite groups

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pac-Man Revival")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.large_font = pygame.font.Font(None, 72)

        self.game_state = START_SCREEN
        self.level = 1
        self.score = 0
        self.high_score = 0 # Not implemented, but good to have
        self.lives = 3
        self.power_pellet_active = False
        self.power_pellet_timer = 0
        self.fruit_spawn_timer = 0 # Timer for when the next fruit can spawn
        self.current_fruit_type = 0
        self.level_complete_timer = 0 # Timer for level transition

        self.player = None
        self.ghosts = pygame.sprite.Group()
        self.dots = pygame.sprite.Group()
        self.power_pellets = pygame.sprite.Group()
        self.fruits = pygame.sprite.Group() # Separate group for fruits
        self.walls = pygame.sprite.Group()
        self.all_sprites = pygame.sprite.Group()

        self.total_dots = 0
        self.dots_eaten_this_level = 0
        self.dots_eaten_for_fruit = 0 # Counter for spawning fruit
        self.fruit_spawn_threshold = 50 # Spawn fruit after this many dots are eaten

        self.load_level()

    def load_level(self):
        # Clear existing sprites
        self.all_sprites.empty()
        self.dots.empty()
        self.power_pellets.empty()
        self.fruits.empty()
        self.walls.empty()
        self.ghosts.empty()

        self.player = Player(14, 23) # Starting position for Pac-Man
        self.all_sprites.add(self.player)

        # Ghost starting positions and house
        ghost_house_center_x, ghost_house_center_y = 14, 15 # Center of ghost house
        ghost_positions = [
            (13, 15, RED, "blinky"),
            (15, 15, PINK, "pinky"),
            (12, 17, CYAN, "inky"),
            (16, 17, ORANGE, "clyde")
        ]

        blinky_ghost_instance = None # To store reference for Inky's AI
        for x, y, color, ai_type in ghost_positions:
            ghost = Ghost(x, y, color, ai_type, (ghost_house_center_x, ghost_house_center_y))
            self.ghosts.add(ghost)
            self.all_sprites.add(ghost)
            if ai_type == "blinky":
                blinky_ghost_instance = ghost

        # Create maze, dots, power pellets
        self.total_dots = 0
        self.dots_eaten_this_level = 0
        self.dots_eaten_for_fruit = 0 # Reset for new level

        for y, row in enumerate(MAZE_LAYOUT):
            for x, tile in enumerate(row):
                if tile == '0': # Wall
                    wall = Wall(x, y)
                    self.walls.add(wall)
                    self.all_sprites.add(wall)
                elif tile == '1': # Path
                    pass # Just a path
                elif tile == '2': # Dot
                    dot = Dot(x, y)
                    self.dots.add(dot)
                    self.all_sprites.add(dot)
                    self.total_dots += 1
                elif tile == '3': # Power Pellet
                    pellet = PowerPellet(x, y)
                    self.power_pellets.add(pellet)
                    self.all_sprites.add(pellet)
                elif tile == '4': # Ghost House Wall
                    # Treat ghost house walls as walls for now.
                    wall = Wall(x, y)
                    self.walls.add(wall)
                    self.all_sprites.add(wall)
                elif tile == '5': # Ghost House Path
                    pass # Path within ghost house

        # Reset game state for the new level
        self.reset_entities_position()
        self.game_state = RUNNING
        self.power_pellet_active = False
        self.power_pellet_timer = 0
        self.fruit_spawn_timer = 0 # Reset fruit spawn timer
        self.level_complete_timer = 0 # Reset timer

    def reset_entities_position(self):
        # Reset player position
        self.player.rect.topleft = (14 * GRID_SIZE, 23 * GRID_SIZE)
        self.player.grid_x, self.player.grid_y = 14, 23
        self.player.direction = STOP
        self.player.next_direction = STOP

        # Reset ghost positions and states
        initial_ghost_positions = [
            (13, 15, RED, "blinky"),
            (15, 15, PINK, "pinky"),
            (12, 17, CYAN, "inky"),
            (16, 17, ORANGE, "clyde")
        ]
        ghost_house_center_x, ghost_house_center_y = 14, 15

        i = 0
        for ghost in self.ghosts:
            x, y, color, ai_type = initial_ghost_positions[i]
            ghost.rect.topleft = (x * GRID_SIZE, y * GRID_SIZE)
            ghost.grid_x, ghost.grid_y = x, y
            ghost.direction = STOP
            ghost.state = "normal"
            ghost.speed = GHOST_NORMAL_SPEED
            ghost.original_color = color
            ghost.image.fill(color)
            ghost.respawn_pos = (ghost_house_center_x, ghost_house_center_y)
            ghost.target_pos = (x, y)
            i += 1

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if self.game_state == START_SCREEN:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self.game_state = RUNNING
                        self.level = 1
                        self.score = 0
                        self.lives = 3
                        self.load_level()
                elif self.game_state == RUNNING:
                    if event.key == pygame.K_UP:
                        self.player.change_direction(UP)
                    elif event.key == pygame.K_DOWN:
                        self.player.change_direction(DOWN)
                    elif event.key == pygame.K_LEFT:
                        self.player.change_direction(LEFT)
                    elif event.key == pygame.K_RIGHT:
                        self.player.change_direction(RIGHT)
                    elif event.key == pygame.K_p:
                        self.game_state = PAUSED
                elif self.game_state == PAUSED:
                    if event.key == pygame.K_p:
                        self.game_state = RUNNING
                elif self.game_state == GAME_OVER:
                    if event.key == pygame.K_RETURN: # Restart
                        self.game_state = START_SCREEN
                        self.level = 1
                        self.score = 0
                        self.lives = 3
                        self.load_level() # Reinitialize for start screen
                    elif event.key == pygame.K_ESCAPE: # Quit
                        pygame.quit()
                        sys.exit()

    def update(self, dt):
        if self.game_state == RUNNING:
            self.player.update(self.walls, dt)

            blinky_ghost_instance = None
            for ghost in self.ghosts:
                if ghost.ai_type == "blinky":
                    blinky_ghost_instance = ghost
                    break # Found Blinky

            for ghost in self.ghosts:
                # Pass necessary info for AI
                ghost.update(self.player.get_grid_pos(), self.player.direction, blinky_ghost_instance.get_grid_pos() if blinky_ghost_instance else (0,0), self.walls, dt)

            self.power_pellets.update(dt)
            self.fruits.update(dt) # Update fruit timers

            # Power pellet timer
            if self.power_pellet_active:
                self.power_pellet_timer -= dt
                if self.power_pellet_timer <= 0:
                    self.power_pellet_active = False
                    for ghost in self.ghosts:
                        if ghost.state == "frightened":
                            ghost.state = "normal"
                            ghost.speed = GHOST_NORMAL_SPEED
                            ghost.image.fill(ghost.original_color)

            # Fruit spawning logic
            # If no fruit is currently on screen, and the spawn timer is active, decrement it.
            if not self.fruits and self.fruit_spawn_timer > 0:
                self.fruit_spawn_timer -= dt
                if self.fruit_spawn_timer <= 0:
                    # Spawn a fruit
                    self.current_fruit_type = (self.level - 1) % len(FRUIT_SCORES)
                    fruit_spawn_x, fruit_spawn_y = 14, 17 # Example spawn location
                    fruit = Fruit(fruit_spawn_x, fruit_spawn_y, self.current_fruit_type)
                    self.fruits.add(fruit)
                    self.all_sprites.add(fruit)
                    self.fruit_spawn_timer = 0 # Reset timer

            # Check if enough dots have been eaten to potentially spawn a fruit
            if not self.fruits and self.dots_eaten_for_fruit >= self.fruit_spawn_threshold:
                # Set a timer for when the fruit should appear
                self.fruit_spawn_timer = FRUIT_DISPLAY_DURATION # Fruit will appear after this duration
                self.dots_eaten_for_fruit = 0 # Reset counter after setting timer

            # Collision detection
            # Player with dots
            dots_eaten = pygame.sprite.spritecollide(self.player, self.dots, True)
            for dot in dots_eaten:
                self.score += DOT_SCORE
                self.dots_eaten_this_level += 1
                self.dots_eaten_for_fruit += 1 # Increment for fruit spawning
                # Play waka-waka sound

            # Player with power pellets
            pellets_eaten = pygame.sprite.spritecollide(self.player, self.power_pellets, True)
            for pellet in pellets_eaten:
                self.score += POWER_PELLET_SCORE
                self.power_pellet_active = True
                self.power_pellet_timer = POWER_PELLET_DURATION
                for ghost in self.ghosts:
                    ghost.set_frightened(POWER_PELLET_DURATION)
                # Play power pellet sound

            # Player with fruit
            fruits_eaten = pygame.sprite.spritecollide(self.player, self.fruits, True) # True to remove fruit on collision
            for fruit in fruits_eaten:
                self.score += FRUIT_SCORES[fruit.fruit_type]
                # Play fruit sound
                self.fruit_spawn_timer = 0 # Immediately reset fruit spawn timer if fruit is eaten

            # Player with ghosts
            collided_ghosts = pygame.sprite.spritecollide(self.player, self.ghosts, False)
            for ghost in collided_ghosts:
                if ghost.state == "frightened":
                    # Score increases for consecutive ghosts eaten.
                    # Using a simplified score progression based on dots eaten.
                    score_index = min(self.dots_eaten_this_level // 10, len(GHOST_EAT_SCORES) - 1) # Example: score increases every 10 dots eaten
                    self.score += GHOST_EAT_SCORES[score_index]
                    ghost.set_eyes()
                    # Play ghost eaten sound
                elif ghost.state == "normal":
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_state = GAME_OVER
                    else:
                        # Reset positions for next life
                        self.reset_entities_position()
                        # Play player death sound
                    break # Only lose one life per collision

            # Check for level completion
            if len(self.dots) == 0: # All dots have been eaten
                self.game_state = LEVEL_COMPLETE
                self.level_complete_timer = LEVEL_COMPLETE_TRANSITION_DURATION # Initialize timer

        elif self.game_state == LEVEL_COMPLETE:
            # Update timer for level transition
            self.level_complete_timer -= dt
            if self.level_complete_timer <= 0:
                self.level += 1 # Increment level for the next load
                self.load_level() # Load the next level

        elif self.game_state == GAME_OVER:
            # No updates needed for game over state, handled by input
            pass

    def draw(self):
        self.screen.fill(BLACK)

        # Draw maze background (optional, can be part of sprites)
        for y, row in enumerate(MAZE_LAYOUT):
            for x, tile in enumerate(row):
                if tile == '0' or tile == '4': # Wall
                    pygame.draw.rect(self.screen, BLUE, (x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE))

        # Draw all sprites
        self.all_sprites.draw(self.screen)

        # Draw UI
        score_text = self.font.render(f"SCORE: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, SCREEN_HEIGHT - 40))
        level_text = self.font.render(f"LEVEL: {self.level}", True, WHITE)
        self.screen.blit(level_text, (SCREEN_WIDTH // 2 - level_text.get_width() // 2, SCREEN_HEIGHT - 40))
        lives_text = self.font.render(f"LIVES: {self.lives}", True, WHITE)
        self.screen.blit(lives_text, (SCREEN_WIDTH - lives_text.get_width() - 10, SCREEN_HEIGHT - 40))

        if self.game_state == PAUSED:
            pause_text = self.large_font.render("PAUSED", True, WHITE)
            self.screen.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
        elif self.game_state == START_SCREEN:
            title_text = self.large_font.render("PAC-MAN", True, YELLOW)
            self.screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, SCREEN_HEIGHT // 3))
            start_prompt = self.font.render("Press SPACE to Start", True, WHITE)
            self.screen.blit(start_prompt, (SCREEN_WIDTH // 2 - start_prompt.get_width() // 2, SCREEN_HEIGHT * 2 // 3))
        elif self.game_state == GAME_OVER:
            game_over_text = self.large_font.render("GAME OVER", True, RED)
            self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 3))
            final_score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
            self.screen.blit(final_score_text, (SCREEN_WIDTH // 2 - final_score_text.get_width() // 2, SCREEN_HEIGHT // 2))
            restart_prompt = self.font.render("Press ENTER to Restart", True, WHITE)
            self.screen.blit(restart_prompt, (SCREEN_WIDTH // 2 - restart_prompt.get_width() // 2, SCREEN_HEIGHT * 2 // 3))
        elif self.game_state == LEVEL_COMPLETE:
            # Display level complete message briefly without freezing
            level_complete_text = self.large_font.render(f"LEVEL {self.level} COMPLETE", True, WHITE)
            self.screen.blit(level_complete_text, (SCREEN_WIDTH // 2 - level_complete_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60) # Delta time in milliseconds

            self.handle_input()
            self.update(dt)
            self.draw()

if __name__ == "__main__":
    game = Game()
    game.run()
