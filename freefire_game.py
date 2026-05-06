import pygame
import random
import math
from enum import Enum

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GREEN = (34, 139, 34)
ORANGE = (255, 165, 0)
SKIN = (255, 200, 124)

class GameState(Enum):
    RUNNING = 1
    GAME_OVER = 2
    PAUSED = 3

class EnvironmentObject:
    def __init__(self, x, y, obj_type):
        self.x = x
        self.y = y
        self.obj_type = obj_type  # 'tree', 'rock', 'grass', 'water', 'mountain'
        
    def draw(self, surface):
        if self.obj_type == 'tree':
            # Tree trunk
            pygame.draw.rect(surface, (101, 67, 33), (self.x, self.y + 20, 15, 30))
            # Tree foliage
            pygame.draw.circle(surface, DARK_GREEN, (self.x + 7, self.y + 15), 25)
            pygame.draw.circle(surface, (34, 139, 34), (self.x + 7, self.y + 20), 20)
            
        elif self.obj_type == 'rock':
            # Large rock
            pygame.draw.polygon(surface, (120, 120, 120), [(self.x, self.y + 15), 
                                                           (self.x + 30, self.y), 
                                                           (self.x + 35, self.y + 20), 
                                                           (self.x + 15, self.y + 30)])
            # Rock highlight
            pygame.draw.polygon(surface, (150, 150, 150), [(self.x + 5, self.y + 10), 
                                                           (self.x + 20, self.y + 5), 
                                                           (self.x + 18, self.y + 15)])
            
        elif self.obj_type == 'water':
            # Water/pond
            pygame.draw.ellipse(surface, (100, 180, 255), (self.x, self.y, 40, 30))
            pygame.draw.ellipse(surface, (120, 200, 255), (self.x + 5, self.y + 5, 30, 20))
            
        elif self.obj_type == 'grass':
            # Grass patch
            for i in range(5):
                pygame.draw.line(surface, DARK_GREEN, 
                               (self.x + i * 6, self.y + 15),
                               (self.x + i * 6, self.y + 10), 2)
            
        elif self.obj_type == 'mountain':
            # Mountain
            pygame.draw.polygon(surface, (140, 140, 140), [(self.x, self.y + 40),
                                                          (self.x + 50, self.y),
                                                          (self.x + 100, self.y + 40)])
            pygame.draw.polygon(surface, (170, 170, 170), [(self.x + 20, self.y + 40),
                                                          (self.x + 50, self.y + 10),
                                                          (self.x + 80, self.y + 40)])
    def __init__(self, name, damage, fire_rate, bullet_speed, spread, mag_size):
        self.name = name
        self.damage = damage
        self.fire_rate = fire_rate  # Lower = faster
        self.bullet_speed = bullet_speed
        self.spread = spread  # Bullet spread in degrees
        self.mag_size = mag_size
        self.ammo = mag_size
        self.reload_time = 30
        self.reload_timer = 0
        
    def can_shoot(self):
        return self.ammo > 0 and self.reload_timer == 0
    
    def shoot(self):
        if self.can_shoot():
            self.ammo -= 1
            return True
        return False
    
    def reload(self):
        if self.reload_timer == 0 and self.ammo < self.mag_size:
            self.reload_timer = self.reload_time
    
    def update(self):
        if self.reload_timer > 0:
            self.reload_timer -= 1

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 25
        self.height = 40
        self.speed = 4
        self.health = 150
        self.max_health = 150
        self.direction = 0  # Angle in degrees
        self.is_moving = False
        self.shoot_timer = 0
        self.invincible_timer = 0
        self.knockback_x = 0
        self.knockback_y = 0
        
        # Weapons: Pistol, SMG, Rifle, Shotgun
        self.weapons = {
            'pistol': Weapon('Pistol', 25, 8, 10, 8, 12),
            'smg': Weapon('SMG', 18, 3, 9, 15, 30),
            'rifle': Weapon('Rifle', 40, 12, 12, 5, 25),
            'shotgun': Weapon('Shotgun', 60, 20, 8, 30, 8)
        }
        self.current_weapon = self.weapons['pistol']
        
    def handle_input(self, keys):
        old_x, old_y = self.x, self.y
        self.is_moving = False
        
        if keys[pygame.K_w]:
            self.y -= self.speed
            self.is_moving = True
        if keys[pygame.K_s]:
            self.y += self.speed
            self.is_moving = True
        if keys[pygame.K_a]:
            self.x -= self.speed
            self.is_moving = True
        if keys[pygame.K_d]:
            self.x += self.speed
            self.is_moving = True
        
        # Apply knockback
        self.x += self.knockback_x
        self.y += self.knockback_y
        self.knockback_x *= 0.85
        self.knockback_y *= 0.85
            
        # Keep player in bounds
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        self.y = max(0, min(self.y, SCREEN_HEIGHT - self.height))
        
        # Weapon switching
        if keys[pygame.K_1]:
            self.current_weapon = self.weapons['pistol']
        if keys[pygame.K_2]:
            self.current_weapon = self.weapons['smg']
        if keys[pygame.K_3]:
            self.current_weapon = self.weapons['rifle']
        if keys[pygame.K_4]:
            self.current_weapon = self.weapons['shotgun']
        
        # Reload
        if keys[pygame.K_r]:
            self.current_weapon.reload()
    
    def shoot(self, mouse_pos):
        dx = mouse_pos[0] - (self.x + self.width//2)
        dy = mouse_pos[1] - (self.y + self.height//2)
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0 and self.current_weapon.can_shoot():
            self.current_weapon.shoot()
            self.shoot_timer = 5
            
            # Create bullets with spread
            bullets = []
            if self.current_weapon.name == 'Shotgun':
                # Shotgun fires multiple pellets
                for _ in range(8):
                    angle = math.atan2(dy, dx) + random.uniform(-self.current_weapon.spread * math.pi / 180, 
                                                                  self.current_weapon.spread * math.pi / 180)
                    vx = math.cos(angle)
                    vy = math.sin(angle)
                    bullets.append(Bullet(self.x + self.width//2, self.y + self.height//2, 
                                        vx, vy, self.current_weapon.bullet_speed, 
                                        self.current_weapon.damage, True))
            else:
                # Single shot with spread
                angle = math.atan2(dy, dx) + random.uniform(-self.current_weapon.spread * math.pi / 180, 
                                                            self.current_weapon.spread * math.pi / 180)
                vx = math.cos(angle)
                vy = math.sin(angle)
                bullets.append(Bullet(self.x + self.width//2, self.y + self.height//2, 
                                    vx, vy, self.current_weapon.bullet_speed,
                                    self.current_weapon.damage, True))
            
            # Knockback from shooting
            self.knockback_x -= (dx / distance) * 0.5
            self.knockback_y -= (dy / distance) * 0.5
            
            return bullets
        return []
    
    def take_damage(self, damage, knockback_x=0, knockback_y=0):
        if self.invincible_timer == 0:
            self.health -= damage
            self.invincible_timer = 10
            self.knockback_x += knockback_x
            self.knockback_y += knockback_y
        
    def draw(self, surface):
        # Draw player as realistic human character
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        
        if self.invincible_timer % 6 < 3:
            alpha = 150
        else:
            alpha = 255
        
        # Head (circle)
        pygame.draw.circle(surface, SKIN, (int(center_x), int(self.y + 5)), 7)
        
        # Eyes
        pygame.draw.circle(surface, BLACK, (int(center_x - 3), int(self.y + 3)), 2)
        pygame.draw.circle(surface, BLACK, (int(center_x + 3), int(self.y + 3)), 2)
        
        # Helmet
        pygame.draw.circle(surface, (100, 100, 100), (int(center_x), int(self.y)), 8, 3)
        
        # Body/Armor (chest plate)
        pygame.draw.rect(surface, (50, 100, 200), (int(self.x + 3), int(self.y + 12), 19, 15))
        pygame.draw.rect(surface, (70, 140, 220), (int(self.x + 5), int(self.y + 14), 15, 11))
        
        # Arms
        pygame.draw.line(surface, SKIN, (int(self.x + 5), int(self.y + 15)), (int(self.x - 2), int(self.y + 18)), 3)
        pygame.draw.line(surface, SKIN, (int(self.x + 20), int(self.y + 15)), (int(self.x + 27), int(self.y + 18)), 3)
        
        # Hands
        pygame.draw.circle(surface, SKIN, (int(self.x - 2), int(self.y + 18)), 3)
        pygame.draw.circle(surface, SKIN, (int(self.x + 27), int(self.y + 18)), 3)
        
        # Legs
        pygame.draw.line(surface, (50, 50, 50), (int(self.x + 8), int(self.y + 27)), (int(self.x + 7), int(self.y + 40)), 4)
        pygame.draw.line(surface, (50, 50, 50), (int(self.x + 17), int(self.y + 27)), (int(self.x + 18), int(self.y + 40)), 4)
        
        # Feet
        pygame.draw.circle(surface, (30, 30, 30), (int(self.x + 7), int(self.y + 40)), 4)
        pygame.draw.circle(surface, (30, 30, 30), (int(self.x + 18), int(self.y + 40)), 4)
        
        # Weapon (rifle/gun held)
        pygame.draw.rect(surface, GRAY, (int(self.x + 22), int(self.y + 14), 15, 3))
        pygame.draw.circle(surface, (80, 80, 80), (int(self.x + 28), int(self.y + 13)), 2)
        
        # Backpack
        pygame.draw.rect(surface, (100, 50, 30), (int(self.x + 6), int(self.y + 16), 13, 10))
        
        # Draw health bar
        health_width = self.width * (self.health / self.max_health)
        pygame.draw.rect(surface, RED, (self.x, self.y - 15, self.width, 4))
        pygame.draw.rect(surface, GREEN, (self.x, self.y - 15, health_width, 4))
        pygame.draw.rect(surface, WHITE, (self.x, self.y - 15, self.width, 4), 1)
        
    def is_alive(self):
        return self.health > 0
    
    def update(self):
        self.invincible_timer = max(0, self.invincible_timer - 1)
        self.shoot_timer = max(0, self.shoot_timer - 1)
        self.current_weapon.update()
        if self.current_weapon.reload_timer > 0 and self.current_weapon.ammo < self.current_weapon.mag_size:
            self.current_weapon.ammo = self.current_weapon.mag_size

class Enemy:
    def __init__(self, x, y, enemy_type='normal'):
        self.x = x
        self.y = y
        self.width = 25
        self.height = 40
        self.speed = 1.5
        self.health = 50
        self.max_health = 50
        self.shoot_timer = 0
        self.shoot_cooldown = 0
        self.enemy_type = enemy_type  # 'normal', 'aggressive', 'sniper'
        self.direction = 0
        self.knockback_x = 0
        self.knockback_y = 0
        self.alert_distance = 500
        self.target_x = x
        self.target_y = y
        
        if enemy_type == 'aggressive':
            self.speed = 2.5
            self.health = 40
            self.max_health = 40
        elif enemy_type == 'sniper':
            self.speed = 1
            self.health = 35
            self.max_health = 35
        
    def update(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        # Different AI behaviors
        if distance < self.alert_distance:
            if self.enemy_type == 'aggressive':
                # Charge towards player
                self.speed = 2.5
                if distance > 0:
                    self.x += (dx / distance) * self.speed
                    self.y += (dy / distance) * self.speed
            elif self.enemy_type == 'sniper':
                # Keep distance
                if distance < 250:
                    self.x -= (dx / distance) * self.speed
                    self.y -= (dy / distance) * self.speed
                elif distance > 350:
                    self.x += (dx / distance) * self.speed
                    self.y += (dy / distance) * self.speed
            else:
                # Normal - patrol
                if distance > 100:
                    self.x += (dx / distance) * self.speed
                    self.y += (dy / distance) * self.speed
        
        # Apply knockback
        self.x += self.knockback_x
        self.y += self.knockback_y
        self.knockback_x *= 0.85
        self.knockback_y *= 0.85
        
        # Keep in bounds
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        self.y = max(0, min(self.y, SCREEN_HEIGHT - self.height))
        
        self.shoot_timer += 1
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        
    def shoot(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        # Different shoot patterns
        if self.enemy_type == 'aggressive':
            shoot_dist = 300
            cooldown = 30
        elif self.enemy_type == 'sniper':
            shoot_dist = 500
            cooldown = 60
        else:
            shoot_dist = 350
            cooldown = 45
        
        if self.shoot_timer > cooldown and distance > 0 and distance < shoot_dist and self.shoot_cooldown == 0:
            self.shoot_timer = 0
            self.shoot_cooldown = cooldown
            
            # Spread fire
            spread = 20 if self.enemy_type == 'normal' else (30 if self.enemy_type == 'aggressive' else 5)
            angle = math.atan2(dy, dx) + random.uniform(-spread * math.pi / 180, spread * math.pi / 180)
            
            bullets = []
            if self.enemy_type == 'aggressive':
                # Burst fire
                for _ in range(2):
                    vx = math.cos(angle)
                    vy = math.sin(angle)
                    bullets.append(Bullet(self.x + self.width//2, self.y + self.height//2,
                                        vx, vy, 8, 15, False))
            else:
                vx = math.cos(angle)
                vy = math.sin(angle)
                bullets.append(Bullet(self.x + self.width//2, self.y + self.height//2,
                                    vx, vy, 9, 20, False))
            
            return bullets
        return []
    
    def take_damage(self, damage, knockback_x=0, knockback_y=0):
        self.health -= damage
        self.knockback_x += knockback_x
        self.knockback_y += knockback_y
        
    def draw(self, surface):
        # Draw enemy as realistic human character
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        
        # Different colors for different enemy types
        if self.enemy_type == 'aggressive':
            skin_color = (200, 180, 140)
            armor_color = (150, 30, 30)
            eye_color = RED
        elif self.enemy_type == 'sniper':
            skin_color = (220, 190, 160)
            armor_color = (60, 60, 60)
            eye_color = YELLOW
        else:
            skin_color = SKIN
            armor_color = (200, 50, 50)
            eye_color = (50, 50, 50)
        
        # Head
        pygame.draw.circle(surface, skin_color, (int(center_x), int(self.y + 5)), 7)
        
        # Eyes
        pygame.draw.circle(surface, eye_color, (int(center_x - 3), int(self.y + 3)), 1)
        pygame.draw.circle(surface, eye_color, (int(center_x + 3), int(self.y + 3)), 1)
        
        # Helmet for aggressive/sniper
        if self.enemy_type != 'normal':
            pygame.draw.circle(surface, (80, 80, 80), (int(center_x), int(self.y)), 8, 2)
        
        # Body/Armor
        pygame.draw.rect(surface, armor_color, (int(self.x + 3), int(self.y + 12), 19, 15))
        pygame.draw.rect(surface, (100, 50, 50), (int(self.x + 5), int(self.y + 14), 15, 11))
        
        # Arms
        pygame.draw.line(surface, skin_color, (int(self.x + 5), int(self.y + 15)), (int(self.x - 1), int(self.y + 18)), 3)
        pygame.draw.line(surface, skin_color, (int(self.x + 20), int(self.y + 15)), (int(self.x + 26), int(self.y + 18)), 3)
        
        # Hands
        pygame.draw.circle(surface, skin_color, (int(self.x - 1), int(self.y + 18)), 2)
        pygame.draw.circle(surface, skin_color, (int(self.x + 26), int(self.y + 18)), 2)
        
        # Legs
        pygame.draw.line(surface, (40, 40, 40), (int(self.x + 8), int(self.y + 27)), (int(self.x + 7), int(self.y + 40)), 4)
        pygame.draw.line(surface, (40, 40, 40), (int(self.x + 17), int(self.y + 27)), (int(self.x + 18), int(self.y + 40)), 4)
        
        # Feet
        pygame.draw.circle(surface, (20, 20, 20), (int(self.x + 7), int(self.y + 40)), 3)
        pygame.draw.circle(surface, (20, 20, 20), (int(self.x + 18), int(self.y + 40)), 3)
        
        # Weapon
        pygame.draw.rect(surface, (100, 100, 100), (int(self.x + 22), int(self.y + 14), 13, 3))
        
        # Enemy type indicator (colored band)
        if self.enemy_type == 'aggressive':
            pygame.draw.rect(surface, RED, (int(self.x), int(self.y), 25, 2))
        elif self.enemy_type == 'sniper':
            pygame.draw.rect(surface, YELLOW, (int(self.x), int(self.y), 25, 2))
        
        # Health bar
        health_width = self.width * (self.health / self.max_health)
        pygame.draw.rect(surface, (80, 80, 80), (self.x, self.y - 12, self.width, 4))
        pygame.draw.rect(surface, GREEN, (self.x, self.y - 12, health_width, 4))
        
    def is_alive(self):
        return self.health > 0

class Bullet:
    def __init__(self, x, y, vx, vy, speed, damage, is_player):
        self.x = x
        self.y = y
        self.vx = vx * speed
        self.vy = vy * speed
        self.radius = 3
        self.damage = damage
        self.is_player = is_player
        self.distance_traveled = 0
        self.max_distance = 1000
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.distance_traveled += math.sqrt(self.vx**2 + self.vy**2)
        
    def is_out_of_bounds(self):
        return (self.x < -10 or self.x > SCREEN_WIDTH + 10 or 
                self.y < -10 or self.y > SCREEN_HEIGHT + 10 or
                self.distance_traveled > self.max_distance)
    
    def draw(self, surface):
        color = YELLOW if self.is_player else ORANGE
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), self.radius)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("FREE FIRE - Battle Royale Combat")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 40)
        self.small_font = pygame.font.Font(None, 24)
        self.tiny_font = pygame.font.Font(None, 18)
        
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.enemies = []
        self.player_bullets = []
        self.enemy_bullets = []
        self.kills = 0
        self.wave = 1
        self.enemies_killed_this_wave = 0
        self.state = GameState.RUNNING
        self.spawn_timer = 0
        self.difficulty_multiplier = 1.0
        
        # Create environment objects
        self.environment_objects = []
        self.create_environment()
        
        # Spawn initial enemies
        self.spawn_wave()
    
    def create_environment(self):
        """Generate natural environment"""
        # Grass background
        for x in range(0, SCREEN_WIDTH, 30):
            for y in range(0, SCREEN_HEIGHT, 30):
                if random.random() > 0.8:
                    self.environment_objects.append(EnvironmentObject(x, y, 'grass'))
        
        # Trees scattered
        for _ in range(8):
            x = random.randint(0, SCREEN_WIDTH - 50)
            y = random.randint(0, SCREEN_HEIGHT - 100)
            self.environment_objects.append(EnvironmentObject(x, y, 'tree'))
        
        # Rocks
        for _ in range(6):
            x = random.randint(0, SCREEN_WIDTH - 40)
            y = random.randint(0, SCREEN_HEIGHT - 40)
            self.environment_objects.append(EnvironmentObject(x, y, 'rock'))
        
        # Water ponds
        for _ in range(3):
            x = random.randint(0, SCREEN_WIDTH - 40)
            y = random.randint(0, SCREEN_HEIGHT - 40)
            self.environment_objects.append(EnvironmentObject(x, y, 'water'))
        
        # Mountains in background
        self.environment_objects.append(EnvironmentObject(100, 50, 'mountain'))
        self.environment_objects.append(EnvironmentObject(SCREEN_WIDTH - 200, 100, 'mountain'))
    
    def spawn_wave(self):
        self.enemies_killed_this_wave = 0
        num_enemies = 3 + self.wave
        
        for _ in range(num_enemies):
            self.spawn_enemy()
    
    def spawn_enemy(self):
        while True:
            x = random.randint(0, SCREEN_WIDTH - 25)
            y = random.randint(0, SCREEN_HEIGHT - 40)
            if abs(x - self.player.x) > 150 or abs(y - self.player.y) > 150:
                # Vary enemy types by wave
                enemy_types = ['normal']
                if self.wave > 2:
                    enemy_types.append('aggressive')
                if self.wave > 4:
                    enemy_types.append('sniper')
                
                enemy_type = random.choice(enemy_types)
                self.enemies.append(Enemy(x, y, enemy_type))
                break
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    bullets = self.player.shoot(pygame.mouse.get_pos())
                    self.player_bullets.extend(bullets)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
        return True
    
    def update(self):
        if self.state == GameState.GAME_OVER:
            return
        
        # Handle player input
        keys = pygame.key.get_pressed()
        self.player.handle_input(keys)
        self.player.update()
        
        # Update bullets
        for bullet in self.player_bullets[:]:
            bullet.update()
            if bullet.is_out_of_bounds():
                self.player_bullets.remove(bullet)
        
        for bullet in self.enemy_bullets[:]:
            bullet.update()
            if bullet.is_out_of_bounds():
                self.enemy_bullets.remove(bullet)
        
        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update(self.player)
            
            # Enemy shooting
            bullets = enemy.shoot(self.player)
            self.enemy_bullets.extend(bullets)
            
            # Check collision with player bullets
            for bullet in self.player_bullets[:]:
                if (abs(bullet.x - enemy.x) < 20 and 
                    abs(bullet.y - enemy.y) < 25):
                    
                    # Calculate knockback
                    dx = enemy.x - bullet.x
                    dy = enemy.y - bullet.y
                    dist = math.sqrt(dx**2 + dy**2)
                    if dist > 0:
                        knockback_force = 2
                        kb_x = (dx / dist) * knockback_force
                        kb_y = (dy / dist) * knockback_force
                    else:
                        kb_x = kb_y = 0
                    
                    enemy.take_damage(bullet.damage, kb_x, kb_y)
                    if bullet in self.player_bullets:
                        self.player_bullets.remove(bullet)
                    
                    if not enemy.is_alive():
                        self.kills += 1
                        self.enemies_killed_this_wave += 1
                        if self.enemies:
                            self.enemies.remove(enemy)
                        
                        # Check for wave completion
                        if len(self.enemies) == 0:
                            self.wave += 1
                            self.difficulty_multiplier += 0.1
                            self.spawn_wave()
                    break
        
        # Check collision with enemy bullets
        for bullet in self.enemy_bullets[:]:
            if (abs(bullet.x - self.player.x) < 25 and 
                abs(bullet.y - self.player.y) < 40):
                
                # Knockback from being shot
                dx = self.player.x - bullet.x
                dy = self.player.y - bullet.y
                dist = math.sqrt(dx**2 + dy**2)
                if dist > 0:
                    knockback_force = 1.5
                    kb_x = (dx / dist) * knockback_force
                    kb_y = (dy / dist) * knockback_force
                else:
                    kb_x = kb_y = 0
                
                self.player.take_damage(bullet.damage, kb_x, kb_y)
                self.enemy_bullets.remove(bullet)
        
        # Check game over
        if not self.player.is_alive():
            self.state = GameState.GAME_OVER
    
    def draw(self):
        # Draw sky gradient effect
        sky_color = (135, 206, 235)  # Sky blue
        self.screen.fill(sky_color)
        
        # Draw far mountains as background
        pygame.draw.polygon(self.screen, (150, 150, 180), [(0, SCREEN_HEIGHT - 100),
                                                           (SCREEN_WIDTH // 3, SCREEN_HEIGHT - 200),
                                                           (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)])
        pygame.draw.polygon(self.screen, (160, 160, 190), [(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 150),
                                                           (SCREEN_WIDTH, SCREEN_HEIGHT - 250),
                                                           (SCREEN_WIDTH, SCREEN_HEIGHT - 100)])
        
        # Draw ground/grass
        pygame.draw.rect(self.screen, (34, 139, 34), (0, SCREEN_HEIGHT - 150, SCREEN_WIDTH, 150))
        pygame.draw.rect(self.screen, (0, 100, 0), (0, SCREEN_HEIGHT - 160, SCREEN_WIDTH, 10))
        
        # Draw clouds
        for i in range(3):
            cloud_x = (i * SCREEN_WIDTH // 3 + self.wave * 5) % SCREEN_WIDTH
            pygame.draw.ellipse(self.screen, WHITE, (cloud_x, 30, 80, 30))
            pygame.draw.ellipse(self.screen, WHITE, (cloud_x + 30, 20, 70, 35))
            pygame.draw.ellipse(self.screen, WHITE, (cloud_x + 60, 30, 60, 30))
        
        # Draw sun
        pygame.draw.circle(self.screen, (255, 220, 0), (SCREEN_WIDTH - 100, 80), 40)
        
        # Draw environment objects (in background)
        for obj in self.environment_objects:
            obj.draw(self.screen)
        
        # Draw border/safe zone
        pygame.draw.rect(self.screen, (100, 200, 100), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), 4)
        
        # Draw player
        self.player.draw(self.screen)
        
        # Draw enemies
        for enemy in self.enemies:
            enemy.draw(self.screen)
        
        # Draw bullets with trails
        for bullet in self.player_bullets:
            bullet.draw(self.screen)
        
        for bullet in self.enemy_bullets:
            bullet.draw(self.screen)
        
        # Draw explosions/hit effects
        if self.player.shoot_timer > 0:
            pygame.draw.circle(self.screen, (255, 150, 0), 
                             (int(self.player.x + self.player.width // 2), 
                              int(self.player.y + self.player.height // 2)), 
                             self.player.shoot_timer * 2, 1)
        
        # Draw UI Panel
        panel_height = 100
        pygame.draw.rect(self.screen, (0, 0, 0), (0, 0, SCREEN_WIDTH, panel_height))
        pygame.draw.line(self.screen, (100, 100, 100), (0, panel_height), (SCREEN_WIDTH, panel_height), 2)
        
        # Left side UI
        kills_text = self.small_font.render(f"KILLS: {self.kills}", True, (0, 255, 0))
        health_text = self.small_font.render(f"HP: {int(self.player.health)}/{int(self.player.max_health)}", True, 
                                            (0, 255, 0) if self.player.health > 75 else ((255, 255, 0) if self.player.health > 30 else (255, 0, 0)))
        enemies_text = self.small_font.render(f"ENEMIES: {len(self.enemies)}", True, (255, 100, 100))
        wave_text = self.small_font.render(f"WAVE: {self.wave}", True, (255, 200, 0))
        
        self.screen.blit(kills_text, (15, 10))
        self.screen.blit(health_text, (15, 35))
        self.screen.blit(enemies_text, (15, 60))
        self.screen.blit(wave_text, (250, 10))
        
        # Center top - Weapon info
        weapon = self.player.current_weapon
        weapon_name = self.small_font.render(f"WEAPON: {weapon.name}", True, (255, 255, 100))
        ammo_text = self.small_font.render(f"AMMO: {weapon.ammo}/{weapon.mag_size}", True, 
                                          (0, 255, 0) if weapon.ammo > 5 else (255, 0, 0))
        
        self.screen.blit(weapon_name, (SCREEN_WIDTH // 2 - 150, 10))
        self.screen.blit(ammo_text, (SCREEN_WIDTH // 2 - 150, 35))
        
        # Reload status
        if weapon.reload_timer > 0:
            reload_text = self.small_font.render("RELOADING...", True, (255, 0, 0))
            self.screen.blit(reload_text, (SCREEN_WIDTH // 2 - 100, 60))
        
        # Right side - Instructions
        instructions = [
            "WASD: Move | Click: Shoot | R: Reload",
            "1-4: Weapon (Pistol/SMG/Rifle/Shotgun)"
        ]
        for i, instr in enumerate(instructions):
            instr_text = self.tiny_font.render(instr, True, (200, 200, 200))
            self.screen.blit(instr_text, (SCREEN_WIDTH - 400, 10 + i * 20))
        
        # Enemy count by type
        normal_count = sum(1 for e in self.enemies if e.enemy_type == 'normal')
        aggressive_count = sum(1 for e in self.enemies if e.enemy_type == 'aggressive')
        sniper_count = sum(1 for e in self.enemies if e.enemy_type == 'sniper')
        
        type_info = f"Normal: {normal_count} | Aggressive: {aggressive_count} | Sniper: {sniper_count}"
        type_text = self.tiny_font.render(type_info, True, (150, 150, 150))
        self.screen.blit(type_text, (SCREEN_WIDTH // 2 - 180, 50))
        
        # Draw game over screen
        if self.state == GameState.GAME_OVER:
            # Semi-transparent dark overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(220)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            # Game over panel
            panel_width = 500
            panel_height = 300
            panel_x = (SCREEN_WIDTH - panel_width) // 2
            panel_y = (SCREEN_HEIGHT - panel_height) // 2
            
            pygame.draw.rect(self.screen, (50, 20, 20), (panel_x, panel_y, panel_width, panel_height))
            pygame.draw.rect(self.screen, (200, 50, 50), (panel_x, panel_y, panel_width, panel_height), 3)
            
            game_over_text = self.font.render("MISSION FAILED", True, (255, 50, 50))
            final_kills = self.font.render(f"FINAL KILLS: {self.kills}", True, WHITE)
            final_wave = self.font.render(f"WAVES SURVIVED: {self.wave}", True, WHITE)
            restart_text = self.small_font.render("Press R to Restart or ESC to Quit", True, (255, 255, 0))
            
            self.screen.blit(game_over_text, (panel_x + 50, panel_y + 30))
            self.screen.blit(final_kills, (panel_x + 70, panel_y + 100))
            self.screen.blit(final_wave, (panel_x + 50, panel_y + 150))
            self.screen.blit(restart_text, (panel_x + 50, panel_y + 230))
        
        pygame.display.flip()
    
    def restart(self):
        self.__init__()
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            
            # Check for restart or quit in game over state
            if self.state == GameState.GAME_OVER:
                keys = pygame.key.get_pressed()
                if keys[pygame.K_r]:
                    self.restart()
                if keys[pygame.K_ESCAPE]:
                    running = False
            
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
