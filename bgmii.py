import pygame
import random
import math

# Initialize Pygame
pygame.init()

# Screen settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("BGMI-Like 2D Battle Royale")
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)
CYAN = (0, 255, 255)
ZONE_COLOR = (0, 0, 255)

# Fonts
font = pygame.font.SysFont(None, 24)

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 20    
        
        self.speed = 5
        self.health = 100
        self.max_health = 100
        self.last_hit_time = 0
        self.gloo_walls = 3

    def move(self, keys):
        move_speed = self.speed * 1.5 if keys[pygame.K_LSHIFT] else self.speed
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.y -= move_speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.y += move_speed
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.x -= move_speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.x += move_speed

        # Keep in bounds
        self.x = max(0, min(SCREEN_WIDTH - self.width, self.x))
        self.y = max(0, min(SCREEN_HEIGHT - self.height, self.y))

    def draw(self, screen):
        pygame.draw.rect(screen, BLUE, (self.x, self.y, self.width, self.height))

    def take_damage(self, damage):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_hit_time > 500:  # 500ms invulnerability
            self.health -= damage
            self.last_hit_time = current_time
            return True
        return False

    def is_alive(self):
        return self.health > 0

class GlooWall:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 40
        self.health = 200

    def draw(self, screen):
        pygame.draw.rect(screen, CYAN, (self.x, self.y, self.width, self.height))

class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 20
        self.speed = 2
        self.health = 50

    def update(self, player):
        # Simple AI: chase player
        dx = player.x - self.x
        dy = player.y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        if distance > 0:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed

    def draw(self, screen):
        pygame.draw.rect(screen, RED, (self.x, self.y, self.width, self.height))

    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0

class Bullet:
    def __init__(self, x, y, target_x, target_y):
        self.x = x
        self.y = y
        self.width = 5
        self.height = 5
        self.speed = 10
        dx = target_x - x
        dy = target_y - y
        distance = math.sqrt(dx**2 + dy**2)
        self.vx = (dx / distance) * self.speed if distance > 0 else 0
        self.vy = (dy / distance) * self.speed if distance > 0 else 0

    def update(self):
        self.x += self.vx
        self.y += self.vy

    def draw(self, screen):
        pygame.draw.rect(screen, YELLOW, (self.x, self.y, self.width, self.height))

    def is_off_screen(self):
        return self.x < 0 or self.x > SCREEN_WIDTH or self.y < 0 or self.y > SCREEN_HEIGHT

def check_collision(rect1, rect2):
    return (rect1.x < rect2.x + rect2.width and rect1.x + rect1.width > rect2.x and
            rect1.y < rect2.y + rect2.height and rect1.y + rect1.height > rect2.y)

def reset_game():
    player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    enemies = [Enemy(random.randint(0, SCREEN_WIDTH - 20), random.randint(0, SCREEN_HEIGHT - 20)) for _ in range(5)]
    bullets = []
    walls = []
    return player, enemies, bullets, walls, 0, 400  # zone radius

player, enemies, bullets, walls, score, zone_radius = reset_game()
game_over = False
victory = False

running = True
while running:
    screen.fill(GREEN)  # Background

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if game_over or victory:
                player, enemies, bullets, walls, score, zone_radius = reset_game()
                game_over = False
                victory = False
            else:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                bullets.append(Bullet(player.x + 10, player.y + 10, mouse_x, mouse_y))
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_e and player.gloo_walls > 0:
                mx, my = pygame.mouse.get_pos()
                walls.append(GlooWall(mx - 20, my - 20))
                player.gloo_walls -= 1

    if not game_over and not victory:
        keys = pygame.key.get_pressed()
        player.move(keys)

        # Zone Logic
        zone_radius -= 0.1
        if zone_radius < 0: zone_radius = 0
        
        # Check if player is outside zone
        center_x, center_y = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        dist_to_center = math.sqrt((player.x - center_x)**2 + (player.y - center_y)**2)
        if dist_to_center > zone_radius:
            player.take_damage(5)

        if not player.is_alive():
            game_over = True

        # Update enemies
        for enemy in enemies[:]:
            prev_x, prev_y = enemy.x, enemy.y
            enemy.update(player)
            
            # Wall collision for enemies
            for wall in walls:
                if check_collision(enemy, wall):
                    enemy.x, enemy.y = prev_x, prev_y # Stop movement
            
            if check_collision(player, enemy):
                player.take_damage(10)
                if not player.is_alive():
                    game_over = True

        # Update bullets
        for bullet in bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                bullets.remove(bullet)
            else:
                # Check wall collision
                hit_wall = False
                for wall in walls:
                    if check_collision(bullet, wall):
                        bullets.remove(bullet)
                        hit_wall = True
                        break
                
                if not hit_wall:
                    for enemy in enemies[:]:
                        if check_collision(bullet, enemy):
                            if enemy.take_damage(25):
                                enemies.remove(enemy)
                                score += 1
                            if bullet in bullets:
                                bullets.remove(bullet)
                            break

        # Win condition
        if not enemies:
            victory = True

    # Draw everything
    player.draw(screen)
    for enemy in enemies:
        enemy.draw(screen)
    for bullet in bullets:
        bullet.draw(screen)
    for wall in walls:
        wall.draw(screen)
    
    # Draw Zone
    pygame.draw.circle(screen, ZONE_COLOR, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2), int(zone_radius), 2)

    # UI
    health_text = font.render(f"Health: {int(player.health)}", True, WHITE)
    score_text = font.render(f"Score: {score}", True, WHITE)
    alive_text = font.render(f"Alive: {len(enemies) + 1}", True, WHITE)
    wall_text = font.render(f"Gloo Walls: {player.gloo_walls}", True, CYAN)
    screen.blit(health_text, (10, 10))
    screen.blit(score_text, (10, 40))
    screen.blit(alive_text, (SCREEN_WIDTH - 100, 10))
    screen.blit(wall_text, (10, 70))

    if game_over:
        text = font.render("GAME OVER - Click to Restart", True, BLACK)
        screen.blit(text, (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2))
    
    if victory:
        text = font.render("BOOYAH! - Click to Restart", True, YELLOW)
        screen.blit(text, (SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2))

    pygame.display.flip()
    clock.tick(60)
    
pygame.quit()
