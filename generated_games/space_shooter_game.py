import pygame
import math
import random
import sys
import os

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# Player settings
PLAYER_SPEED = 300
PLAYER_ACCELERATION = 1000
PLAYER_FRICTION = 800
PLAYER_MAX_SPEED = 400
PLAYER_SHOOT_COOLDOWN_BASE = 0.3  # seconds
PLAYER_LIVES = 3
PLAYER_INVINCIBILITY_DURATION = 1.5 # seconds

# Projectile settings
PLAYER_PROJECTILE_SPEED = 600
ENEMY_PROJECTILE_SPEED_BASE = 400
PROJECTILE_DAMAGE = 10
PROJECTILE_WIDTH = 5
PROJECTILE_HEIGHT = 15

# Enemy settings
ENEMY_BASE_SPEED = 100
ENEMY_SPAWN_RATE = 0.5  # seconds (faster spawning for more dynamic waves)
ENEMY_TYPES_BASE = {
    "grunt": {"sprite": "enemy_grunt.png", "health": 20, "score": 100, "speed_mult": 1.0, "pattern": "straight", "attack_cooldown_mult": 1.0, "projectile_speed_mult": 1.0, "projectile_damage": 5},
    "seeker": {"sprite": "enemy_seeker.png", "health": 30, "score": 150, "speed_mult": 0.8, "pattern": "seek", "attack_cooldown_mult": 0.8, "projectile_speed_mult": 1.1, "projectile_damage": 7},
    "barrage": {"sprite": "enemy_barrage.png", "health": 25, "score": 120, "speed_mult": 0.9, "pattern": "sine", "attack_cooldown_mult": 1.2, "projectile_speed_mult": 1.0, "projectile_damage": 6},
    "turret": {"sprite": "enemy_turret.png", "health": 50, "score": 200, "speed_mult": 0.0, "pattern": "stationary", "attack_cooldown_mult": 0.5, "projectile_speed_mult": 1.2, "projectile_damage": 8},
}

# Power-up settings
POWERUP_SPAWN_RATE = 8.0 # seconds
POWERUP_TYPES = {
    "rapid_fire": {"sprite": "powerup_rapid_fire.png", "duration": 10, "effect": "fire_rate_boost", "boost_amount": 2.0},
    "shield": {"sprite": "powerup_shield.png", "duration": 15, "effect": "shield"},
    "extra_life": {"sprite": "powerup_extra_life.png", "duration": 0, "effect": "extra_life"},
    "score_boost": {"sprite": "powerup_score_boost.png", "duration": 20, "effect": "score_multiplier", "multiplier": 2.0},
}

# Game states
STATE_START_MENU = 0
STATE_RUNNING = 1
STATE_PAUSED = 2
STATE_GAME_OVER = 3
STATE_LEVEL_COMPLETE = 4

# --- Asset Loading ---
def load_assets():
    assets = {}
    try:
        # Load background and scale it
        background_img = pygame.image.load("assets/background.png").convert()
        assets["background"] = pygame.transform.scale(background_img, (SCREEN_WIDTH, SCREEN_HEIGHT))

        # Player sprite
        player_img = pygame.image.load("assets/player.png").convert_alpha()
        assets["player"] = pygame.transform.scale(player_img, (50, 50))

        # Projectiles
        player_proj_surf = pygame.Surface((PROJECTILE_WIDTH, PROJECTILE_HEIGHT), pygame.SRCALPHA)
        player_proj_surf.fill(YELLOW)
        assets["player_projectile"] = player_proj_surf

        enemy_proj_surf = pygame.Surface((PROJECTILE_WIDTH // 2, PROJECTILE_HEIGHT // 2), pygame.SRCALPHA)
        enemy_proj_surf.fill(RED)
        assets["enemy_projectile"] = enemy_proj_surf

        # Enemies
        for key, data in ENEMY_TYPES_BASE.items():
            try:
                enemy_img = pygame.image.load(f"assets/{data['sprite']}").convert_alpha()
                assets[key] = pygame.transform.scale(enemy_img, (40, 40))
            except pygame.error:
                print(f"Warning: Sprite for {key} ({data['sprite']}) not found. Using placeholder.")
                placeholder = pygame.Surface((40, 40), pygame.SRCALPHA)
                placeholder.fill((random.randint(100, 255), random.randint(0, 100), random.randint(0, 100), 200)) # Semi-transparent color
                assets[key] = placeholder

        # Power-ups
        for key, data in POWERUP_TYPES.items():
            try:
                powerup_img = pygame.image.load(f"assets/{data['sprite']}").convert_alpha()
                assets[key] = pygame.transform.scale(powerup_img, (30, 30))
            except pygame.error:
                print(f"Warning: Sprite for {key} ({data['sprite']}) not found. Using placeholder.")
                placeholder = pygame.Surface((30, 30), pygame.SRCALPHA)
                placeholder.fill((255, 255, 0, 180)) # Semi-transparent yellow
                assets[key] = placeholder

        # Fonts
        assets["font_large"] = pygame.font.Font(None, 72)
        assets["font_medium"] = pygame.font.Font(None, 48)
        assets["font_small"] = pygame.font.Font(None, 36)

    except pygame.error as e:
        print(f"Error loading assets: {e}")
        print("Please ensure all required image files are in the 'assets' folder.")
        pygame.quit()
        sys.exit()
    return assets

# --- Game Objects ---

class Entity(pygame.sprite.Sprite):
    def __init__(self, x, y, sprite, width, height):
        super().__init__()
        self.original_image = pygame.transform.scale(sprite, (width, height))
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(x, y))
        self.position = pygame.math.Vector2(x, y)
        self.velocity = pygame.math.Vector2(0, 0)
        self.acceleration_val = 0
        self.friction_val = 0
        self.max_speed_val = float('inf')
        self.acceleration_vector = pygame.math.Vector2(0, 0) # Will be set by caller

    def update(self, dt):
        # Apply friction
        if self.velocity.length() > 0:
            friction_force = self.velocity.normalize() * -self.friction_val
            self.velocity += friction_force * dt
            # Prevent overshooting zero velocity
            if self.velocity.length() < self.friction_val * dt:
                self.velocity = pygame.math.Vector2(0, 0)

        # Apply acceleration
        if self.acceleration_val > 0 and self.acceleration_vector.length() > 0:
             self.velocity += self.acceleration_vector * self.acceleration_val * dt

        # Cap speed
        if self.velocity.length() > self.max_speed_val:
            self.velocity = self.velocity.normalize() * self.max_speed_val

        self.position += self.velocity * dt

        # Clamp position to screen boundaries based on sprite dimensions
        self.position.x = max(self.rect.width / 2, min(SCREEN_WIDTH - self.rect.width / 2, self.position.x))
        self.position.y = max(self.rect.height / 2, min(SCREEN_HEIGHT - self.rect.height / 2, self.position.y))
        self.rect.center = (int(self.position.x), int(self.position.y))

    def draw(self, surface):
        surface.blit(self.image, self.rect)

class Player(Entity):
    def __init__(self, x, y, sprite, assets, game):
        super().__init__(x, y, sprite, 50, 50)
        self.assets = assets
        self.game = game # Reference to the game instance
        self.velocity = pygame.math.Vector2(0, 0)
        self.acceleration_vector = pygame.math.Vector2(0, 0) # Will be set by input
        self.acceleration_val = PLAYER_ACCELERATION
        self.friction_val = PLAYER_FRICTION
        self.max_speed_val = PLAYER_MAX_SPEED
        self.lives = PLAYER_LIVES
        self.score = 0
        self.shoot_cooldown_timer = 0
        self.weapon_fire_rate_boost = 1.0
        self.active_powerups = {} # Stores active powerup effects like 'shield': True
        self.powerup_active_timers = {} # Stores remaining duration for powerups like 'rapid_fire': remaining_time

        self.is_invincible = False
        self.invincible_timer = 0

    def handle_input(self, keys, dt):
        self.acceleration_vector = pygame.math.Vector2(0, 0)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.acceleration_vector.x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.acceleration_vector.x += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.acceleration_vector.y -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.acceleration_vector.y += 1

        if self.acceleration_vector.length() > 0:
            self.acceleration_vector.normalize_ip()

        # Shooting
        self.shoot_cooldown_timer -= dt
        if keys[pygame.K_SPACE] and self.shoot_cooldown_timer <= 0:
            self.fire_weapon()
            self.shoot_cooldown_timer = PLAYER_SHOOT_COOLDOWN_BASE / self.weapon_fire_rate_boost

    def fire_weapon(self):
        projectile_pos = self.position + pygame.math.Vector2(0, -self.rect.height / 2)
        new_projectile = Projectile(projectile_pos.x, projectile_pos.y, self.assets["player_projectile"], PROJECTILE_WIDTH, PROJECTILE_HEIGHT, PLAYER_PROJECTILE_SPEED, "player", PROJECTILE_DAMAGE, self.game)
        self.game.player_projectiles.add(new_projectile)
        self.game.all_sprites.add(new_projectile)

    def take_damage(self):
        if self.is_invincible:
            return False # Cannot take damage while invincible
        if self.active_powerups.get('shield', False):
            print("Shield absorbed damage!")
            # Shield is consumed on hit, handled by powerup timer update
            return False # Damage absorbed, player not dead
        else:
            self.lives -= 1
            print(f"Player took damage. Lives left: {self.lives}")
            if self.lives <= 0:
                return True # Player is dead
            else:
                self.is_invincible = True
                self.invincible_timer = PLAYER_INVINCIBILITY_DURATION
                # Reset position and velocity for respawn
                self.position = pygame.math.Vector2(SCREEN_WIDTH // 2, SCREEN_HEIGHT - self.rect.height / 2)
                self.velocity = pygame.math.Vector2(0, 0)
                self.rect.center = (int(self.position.x), int(self.position.y))
                return False # Player survived

    def update(self, dt):
        super().update(dt) # Handles movement, friction, acceleration, capping speed, and boundary clamping

        # Update powerup timers
        powerups_to_remove = []
        for powerup_key, remaining_time in self.powerup_active_timers.items():
            self.powerup_active_timers[powerup_key] -= dt
            if self.powerup_active_timers[powerup_key] <= 0:
                powerups_to_remove.append(powerup_key)

        for powerup_key in powerups_to_remove:
            self.deactivate_powerup(powerup_key)

        # Update invincibility timer
        if self.is_invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.is_invincible = False
                self.image = self.original_image # Reset image
            else:
                # Flashing effect for invincibility
                if int(self.invincible_timer * 10) % 2 == 0:
                    self.image = pygame.Surface(self.original_image.get_size(), pygame.SRCALPHA)
                    self.image.blit(self.original_image, (0,0))
                    self.image.set_alpha(128)
                else:
                    self.image = self.original_image

    def apply_powerup(self, powerup_type):
        if powerup_type == "rapid_fire":
            self.weapon_fire_rate_boost = POWERUP_TYPES["rapid_fire"]["boost_amount"]
            self.powerup_active_timers["rapid_fire"] = POWERUP_TYPES["rapid_fire"]["duration"]
            self.active_powerups['rapid_fire'] = True
            print("Rapid Fire activated!")
        elif powerup_type == "shield":
            self.active_powerups['shield'] = True
            self.powerup_active_timers["shield"] = POWERUP_TYPES["shield"]["duration"]
            print("Shield activated!")
        elif powerup_type == "extra_life":
            self.lives += 1
            print("Extra Life gained!")
        elif powerup_type == "score_multiplier":
            self.active_powerups['score_multiplier'] = True
            self.powerup_active_timers["score_multiplier"] = POWERUP_TYPES["score_boost"]["duration"]
            print("Score Multiplier activated!")

    def deactivate_powerup(self, powerup_key):
        print(f"{powerup_key.replace('_', ' ').title()} deactivated.")
        if powerup_key == "rapid_fire":
            self.weapon_fire_rate_boost = 1.0
            self.active_powerups.pop('rapid_fire', None)
        elif powerup_key == "shield":
            self.active_powerups.pop('shield', None)
        elif powerup_key == "score_multiplier":
            self.active_powerups.pop('score_multiplier', None)
        self.powerup_active_timers.pop(powerup_key, None)

    def reset_powerups(self):
        # Reset all active powerup states and timers
        keys_to_reset = list(self.active_powerups.keys())
        for key in keys_to_reset:
            self.deactivate_powerup(key)
        self.weapon_fire_rate_boost = 1.0 # Ensure base is reset
        self.score_multiplier = 1.0 # Ensure base is reset


class Enemy(Entity):
    def __init__(self, x, y, sprite_key, enemy_data, assets, game):
        super().__init__(x, y, assets[sprite_key], 40, 40)
        self.assets = assets
        self.game = game # Reference to the game instance
        self.sprite_key = sprite_key
        self.enemy_data_base = enemy_data # Store base stats
        self.health = enemy_data["health"]
        self.score_value = enemy_data["score"]
        self.attack_cooldown_timer = random.uniform(0, enemy_data["attack_cooldown_mult"] * 1.5) # Randomize initial cooldown
        self.attack_cooldown_max = enemy_data["attack_cooldown_mult"]
        self.projectile_speed = ENEMY_PROJECTILE_SPEED_BASE * enemy_data["projectile_speed_mult"]
        self.projectile_damage = enemy_data["projectile_damage"]
        self.pattern = enemy_data["pattern"]
        self.base_speed = ENEMY_BASE_SPEED * enemy_data["speed_mult"]

        self.sine_wave_amplitude = 50
        self.sine_wave_frequency = 0.005
        self.sine_wave_phase = random.uniform(0, 2 * math.pi)
        self.seek_strength = 0.1 # Factor for seeking behavior

        # Initialize velocity based on pattern
        if self.pattern == "stationary":
            self.velocity = pygame.math.Vector2(0, 0)
        else:
            self.velocity = pygame.math.Vector2(0, self.base_speed)

    def update(self, dt):
        player_pos = self.game.player.position if self.game.player and self.game.player.alive() else pygame.math.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)

        # Movement logic based on pattern
        if self.pattern == "straight":
            self.velocity = pygame.math.Vector2(0, self.base_speed)
        elif self.pattern == "seek":
            direction_to_player = player_pos - self.position
            if direction_to_player.length() > 0:
                # Move downwards and slightly towards player's horizontal position
                horizontal_move = direction_to_player.x * self.seek_strength
                # Combine vertical and horizontal movement, normalize and scale by base speed
                combined_direction = pygame.math.Vector2(horizontal_move, self.base_speed).normalize()
                self.velocity = combined_direction * self.base_speed
            else:
                self.velocity = pygame.math.Vector2(0, self.base_speed)
        elif self.pattern == "sine":
            self.sine_wave_phase += self.sine_wave_frequency * (dt * 60) # Scale frequency with dt
            offset_x = self.sine_wave_amplitude * math.sin(self.sine_wave_phase)
            # Apply sine wave movement to position directly, then set velocity for Entity update
            self.position.x += offset_x * (dt * 5) # Adjust speed of sine wave movement
            self.velocity = pygame.math.Vector2(0, self.base_speed)
        elif self.pattern == "stationary":
            self.velocity = pygame.math.Vector2(0, 0)

        # Update entity position based on velocity and apply boundaries
        super().update(dt)

        # Enemy specific boundary handling (remove if off bottom)
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

        # Attack cooldown
        self.attack_cooldown_timer -= dt
        if self.attack_cooldown_timer <= 0:
            self.attack()
            self.attack_cooldown_timer = self.attack_cooldown_max

    def attack(self):
        if self.pattern == "stationary" or self.pattern == "seeker" or self.pattern == "grunt": # Enemies that shoot
            projectile_pos = self.position + pygame.math.Vector2(0, self.rect.height / 2)
            new_projectile = Projectile(projectile_pos.x, projectile_pos.y, self.game.assets["enemy_projectile"], PROJECTILE_WIDTH // 2, PROJECTILE_HEIGHT // 2, self.projectile_speed, "enemy", self.projectile_damage, self.game)
            self.game.enemy_projectiles.add(new_projectile)
            self.game.all_sprites.add(new_projectile)

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.kill()
            return self.score_value
        return 0

class Projectile(Entity):
    def __init__(self, x, y, sprite, width, height, speed, owner, damage, game):
        super().__init__(x, y, sprite, width, height)
        self.owner = owner
        self.damage = damage
        self.speed = speed
        self.game = game # Reference to the game instance

        if owner == "player":
            self.velocity = pygame.math.Vector2(0, -1) # Player projectiles move up
        else: # Enemy projectile
            self.velocity = pygame.math.Vector2(0, 1) # Enemy projectiles move down
        self.velocity *= self.speed

    def update(self, dt):
        super().update(dt)
        # Remove projectile if it goes off-screen
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()

class PowerUp(Entity):
    def __init__(self, x, y, sprite_key, assets, game):
        super().__init__(x, y, assets[sprite_key], 30, 30)
        self.assets = assets
        self.game = game # Reference to the game instance
        self.sprite_key = sprite_key
        self.type = POWERUP_TYPES[sprite_key]["effect"]
        self.duration = POWERUP_TYPES[sprite_key]["duration"]
        self.spawn_time = pygame.time.get_ticks() / 1000.0
        self.velocity = pygame.math.Vector2(0, 50) # Powerups drift downwards slowly

    def update(self, dt):
        super().update(dt)
        # Remove power-up if it goes off-screen or duration expires (if applicable)
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
        if self.duration > 0 and (pygame.time.get_ticks() / 1000.0 - self.spawn_time) > self.duration:
            self.kill()

# --- Game Class ---

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Stellar Vanguard")
        self.clock = pygame.time.Clock()
        self.assets = load_assets()
        self.game_state = STATE_START_MENU

        self.player = None
        self.enemies = pygame.sprite.Group()
        self.player_projectiles = pygame.sprite.Group()
        self.enemy_projectiles = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.all_sprites = pygame.sprite.Group()

        self.score = 0
        self.wave = 0
        self.enemy_spawn_timer = 0
        self.powerup_spawn_timer = 0
        self.wave_enemies_remaining = 0
        self.current_wave_config = {}
        self.current_wave_enemy_stats = {} # Stores stats for enemies in the current wave

        self.ui_manager = UIManager(self.assets)

    def reset_game(self):
        # Remove existing sprites before creating new ones
        self.all_sprites.empty()
        self.enemies.empty()
        self.player_projectiles.empty()
        self.enemy_projectiles.empty()
        self.powerups.empty()

        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50, self.assets["player"], self.assets, self)
        self.all_sprites.add(self.player)

        self.score = 0
        self.wave = 0
        self.enemy_spawn_timer = 0
        self.powerup_spawn_timer = 0
        self.wave_enemies_remaining = 0
        self.player.lives = PLAYER_LIVES
        self.player.reset_powerups() # Ensure all powerup states are cleared

    def start_wave(self):
        self.wave += 1
        self.wave_enemies_remaining = 0
        self.enemy_spawn_timer = 0
        self.powerup_spawn_timer = 0

        # Generate wave config and apply stats for this wave
        self.current_wave_config = self.generate_wave_config(self.wave)
        self.current_wave_enemy_stats = self.apply_wave_stats(self.current_wave_config)

        self.wave_enemies_remaining = sum(count for _, count in self.current_wave_config.get("spawns", []))
        print(f"Starting Wave {self.wave} with {self.wave_enemies_remaining} enemies.")

    def generate_wave_config(self, wave_num):
        config = {"spawns": [], "enemy_types": list(ENEMY_TYPES_BASE.keys())}
        num_enemies = min(10 + wave_num * 2, 30)
        enemy_pool = list(ENEMY_TYPES_BASE.keys())

        if wave_num >= 3:
            if "turret" not in enemy_pool: enemy_pool.append("turret")
        if wave_num >= 5:
            if "seeker" not in enemy_pool: enemy_pool.append("seeker")
        if wave_num >= 7:
            if "barrage" not in enemy_pool: enemy_pool.append("barrage")

        # Distribute enemies, ensuring some variety
        for i in range(num_enemies):
            enemy_type = random.choice(enemy_pool)
            config["spawns"].append((enemy_type, 1))

        # Special wave configurations
        if wave_num % 5 == 0: # Special wave every 5 waves
            config["spawns"].extend([("turret", 2), ("grunt", 5)])
            num_enemies += 7 # Adjust total count for special waves

        # Shuffle spawns to make them less predictable
        random.shuffle(config["spawns"])
        return config

    def apply_wave_stats(self, wave_config):
        # Create a deep copy of base stats and modify them for the current wave
        wave_stats = {}
        difficulty_multiplier = 1.0 + (self.wave - 1) * 0.08 # Increase difficulty over waves

        for key, base_data in ENEMY_TYPES_BASE.items():
            modified_data = base_data.copy()
            modified_data["health"] = max(1, int(base_data["health"] * difficulty_multiplier))
            modified_data["speed_mult"] *= (1 + (self.wave - 1) * 0.02) # Slight speed increase
            modified_data["attack_cooldown_mult"] = max(0.3, base_data["attack_cooldown_mult"] / (1 + (self.wave - 1) * 0.01)) # Faster attacks
            modified_data["projectile_speed_mult"] *= (1 + (self.wave - 1) * 0.01)
            wave_stats[key] = modified_data
        return wave_stats

    def spawn_enemies(self, dt):
        self.enemy_spawn_timer -= dt
        if self.enemy_spawn_timer <= 0 and self.wave_enemies_remaining > 0:
            wave_spawns = self.current_wave_config.get("spawns", [])
            if not wave_spawns: return

            # Find an enemy type with remaining count
            available_spawns = [(etype, count) for etype, count in wave_spawns if count > 0]
            if not available_spawns: return

            enemy_type_key, _ = random.choice(available_spawns)
            # Use the wave-specific stats
            enemy_data = self.current_wave_enemy_stats.get(enemy_type_key, ENEMY_TYPES_BASE[enemy_type_key])

            # Decrement count in the wave config
            for i in range(len(wave_spawns)):
                if wave_spawns[i][0] == enemy_type_key:
                    wave_spawns[i] = (enemy_type_key, wave_spawns[i][1] - 1)
                    break

            x = random.randint(50, SCREEN_WIDTH - 50)
            y = -50 # Spawn off-screen top
            enemy = Enemy(x, y, enemy_type_key, enemy_data, self.assets, self)
            self.enemies.add(enemy)
            self.all_sprites.add(enemy)
            self.wave_enemies_remaining -= 1
            self.enemy_spawn_timer = ENEMY_SPAWN_RATE

    def spawn_powerup(self, dt):
        self.powerup_spawn_timer -= dt
        if self.powerup_spawn_timer <= 0:
            if random.random() < 0.25: # 25% chance to spawn a powerup
                powerup_key = random.choice(list(POWERUP_TYPES.keys()))
                x = random.randint(50, SCREEN_WIDTH - 50)
                y = -50
                powerup = PowerUp(x, y, powerup_key, self.assets, self)
                self.powerups.add(powerup)
                self.all_sprites.add(powerup)
            self.powerup_spawn_timer = POWERUP_SPAWN_RATE

    def handle_collisions(self):
        # Player Projectiles vs Enemies
        for proj in self.player_projectiles:
            if proj.alive(): # Check if projectile is still alive
                enemy_hit = pygame.sprite.spritecollideany(proj, self.enemies)
                if enemy_hit and enemy_hit.alive():
                    score_gained = enemy_hit.take_damage(proj.damage)
                    if score_gained > 0:
                        self.score += score_gained * self.player.active_powerups.get('score_multiplier', 1.0)
                    proj.kill()

        # Enemy Projectiles vs Player
        for proj in self.enemy_projectiles:
            if proj.alive() and self.player.alive() and not self.player.is_invincible:
                if pygame.sprite.collide_rect(proj, self.player):
                    if self.player.take_damage(): # Returns True if player dies
                        self.game_state = STATE_GAME_OVER
                    proj.kill()

        # Player vs Enemies (collision check only if player is not invincible)
        if self.player.alive() and not self.player.is_invincible:
            collided_enemies = pygame.sprite.spritecollide(self.player, self.enemies, False)
            for enemy in collided_enemies:
                if enemy.alive():
                    if self.player.take_damage(): # Returns True if player dies
                        self.game_state = STATE_GAME_OVER
                        break # Player died, stop processing collisions for this frame

                    # score_gained = enemy.take_damage(self.player.health) # Example: Player ramming damage
                    score_gained = enemy.take_damage(PROJECTILE_DAMAGE)
                    if score_gained > 0:
                        self.score += score_gained * self.player.active_powerups.get('score_multiplier', 1.0)

        # Player vs Powerups
        if self.player.alive():
            collided_powerups = pygame.sprite.spritecollide(self.player, self.powerups, True) # True removes powerup from group
            for powerup in collided_powerups:
                if powerup.alive(): # Ensure powerup wasn't already removed
                    self.player.apply_powerup(powerup.type)


    def update(self, dt):
        if self.game_state == STATE_RUNNING:
            self.player.handle_input(pygame.key.get_pressed(), dt)
            self.player.update(dt)
            self.all_sprites.update(dt) # Update all sprites (enemies, projectiles, powerups)

            self.spawn_enemies(dt)
            self.spawn_powerup(dt)
            self.handle_collisions()

            # Check for wave completion
            if self.wave_enemies_remaining <= 0 and len(self.enemies) == 0:
                self.game_state = STATE_LEVEL_COMPLETE

        elif self.game_state == STATE_LEVEL_COMPLETE:
            self.start_wave()
            self.game_state = STATE_RUNNING # Immediately start the new wave

        elif self.game_state == STATE_GAME_OVER:
            pass # Wait for user input

        elif self.game_state == STATE_START_MENU or self.game_state == STATE_PAUSED:
            pass # Wait for user input

    def render(self):
        self.screen.blit(self.assets["background"], (0, 0))

        if self.game_state == STATE_RUNNING or self.game_state == STATE_LEVEL_COMPLETE:
            self.all_sprites.draw(self.screen)
            self.ui_manager.draw_hud(self.screen, self.score, self.player.lives, self.wave)
        elif self.game_state == STATE_START_MENU:
            self.ui_manager.draw_start_menu(self.screen)
        elif self.game_state == STATE_PAUSED:
            self.all_sprites.draw(self.screen) # Draw game elements underneath
            self.ui_manager.draw_pause_menu(self.screen)
        elif self.game_state == STATE_GAME_OVER:
            self.ui_manager.draw_game_over_screen(self.screen, self.score)

        pygame.display.flip()

    def run(self):
        running = True
        dt = 0 # Delta time initialized to 0

        while running:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        if self.game_state == STATE_RUNNING:
                            self.game_state = STATE_PAUSED
                        elif self.game_state == STATE_PAUSED:
                            self.game_state = STATE_RUNNING
                    
                    if self.game_state == STATE_START_MENU:
                        if event.key == pygame.K_RETURN: # Start game
                            self.reset_game()
                            self.start_wave()
                            self.game_state = STATE_RUNNING
                        if event.key == pygame.K_ESCAPE: # Quit
                            running = False
                    elif self.game_state == STATE_GAME_OVER:
                        if event.key == pygame.K_r: # Retry
                            self.reset_game()
                            self.start_wave()
                            self.game_state = STATE_RUNNING
                        if event.key == pygame.K_q: # Quit
                            running = False
                    elif self.game_state == STATE_PAUSED:
                        if event.key == pygame.K_r: # Resume
                            self.game_state = STATE_RUNNING
                        if event.key == pygame.K_q: # Quit
                            self.game_state = STATE_START_MENU # Go back to menu

            if self.game_state == STATE_RUNNING or self.game_state == STATE_LEVEL_COMPLETE:
                self.update(dt)
                self.render()
            elif self.game_state == STATE_START_MENU or self.game_state == STATE_PAUSED or self.game_state == STATE_GAME_OVER:
                self.render() # Render menus/screens

        pygame.quit()
        sys.exit()

class UIManager:
    def __init__(self, assets):
        self.assets = assets

    def draw_hud(self, surface, score, lives, wave):
        score_text = self.assets["font_small"].render(f"Score: {score}", True, WHITE)
        lives_text = self.assets["font_small"].render(f"Lives: {lives}", True, WHITE)
        wave_text = self.assets["font_small"].render(f"Wave: {wave}", True, WHITE)

        surface.blit(score_text, (10, 10))
        surface.blit(lives_text, (10, 40))
        surface.blit(wave_text, (10, 70))

    def draw_start_menu(self, surface):
        title_text = self.assets["font_large"].render("Stellar Vanguard", True, WHITE)
        start_text = self.assets["font_medium"].render("Press ENTER to Start", True, WHITE)
        quit_text = self.assets["font_medium"].render("Press ESC to Quit", True, WHITE)

        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))

        surface.blit(title_text, title_rect)
        surface.blit(start_text, start_rect)
        surface.blit(quit_text, quit_rect)

    def draw_pause_menu(self, surface):
        pause_text = self.assets["font_large"].render("PAUSED", True, WHITE)
        resume_text = self.assets["font_medium"].render("Press R to Resume", True, WHITE)
        quit_text = self.assets["font_medium"].render("Press Q to Quit", True, WHITE)

        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))

        surface.blit(pause_text, pause_rect)
        surface.blit(resume_text, resume_rect)
        surface.blit(quit_text, quit_rect)

    def draw_game_over_screen(self, surface, score):
        game_over_text = self.assets["font_large"].render("GAME OVER", True, RED)
        score_text = self.assets["font_medium"].render(f"Final Score: {score}", True, WHITE)
        retry_text = self.assets["font_medium"].render("Press R to Retry", True, WHITE)
        quit_text = self.assets["font_medium"].render("Press Q to Quit", True, WHITE)

        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        retry_rect = retry_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))

        surface.blit(game_over_text, game_over_rect)
        surface.blit(score_text, score_rect)
        surface.blit(retry_text, retry_rect)
        surface.blit(quit_text, quit_rect)

# --- Helper function for dummy asset creation ---
def create_dummy_asset(filepath, size, color=(255, 255, 255, 255), is_alpha=True):
    try:
        if not os.path.exists(os.path.dirname(filepath)):
            os.makedirs(os.path.dirname(filepath))
        
        surface = pygame.Surface(size, pygame.SRCALPHA if is_alpha else 0)
        surface.fill(color)
        pygame.image.save(surface, filepath)
        print(f"Created dummy asset: {filepath}")
    except Exception as e:
        print(f"Error creating dummy asset {filepath}: {e}")

# --- Main Execution ---
if __name__ == "__main__":
    # Ensure assets directory exists
    if not os.path.exists("assets"):
        os.makedirs("assets")

    # Create dummy asset files if they don't exist
    dummy_assets_to_create = {
        "assets/player.png": ((50, 50), (0, 0, 255)), # Blue player
        "assets/background.png": ((SCREEN_WIDTH, SCREEN_HEIGHT), (30, 30, 50)), # Dark blue-grey background
        "assets/enemy_grunt.png": ((40, 40), (255, 100, 100)), # Reddish grunt
        "assets/enemy_seeker.png": ((40, 40), (100, 255, 100)), # Greenish seeker
        "assets/enemy_barrage.png": ((40, 40), (100, 100, 255)), # Bluish barrage
        "assets/enemy_turret.png": ((40, 40), (200, 100, 200)), # Purplish turret
        "assets/powerup_rapid_fire.png": ((30, 30), (255, 0, 0, 180)), # Semi-transparent red
        "assets/powerup_shield.png": ((30, 30), (0, 255, 255, 180)), # Semi-transparent cyan
        "assets/powerup_extra_life.png": ((30, 30), (255, 255, 0, 180)), # Semi-transparent yellow
        "assets/powerup_score_boost.png": ((30, 30), (255, 165, 0, 180)), # Semi-transparent orange
    }

    for filepath, (size, color) in dummy_assets_to_create.items():
        if not os.path.exists(filepath):
            create_dummy_asset(filepath, size, color)

    game = Game()
    game.run()
