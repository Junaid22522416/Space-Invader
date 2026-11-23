"""
Module Code: COM4008 Programming Concepts
Assignment: CW1 Project - Space Invaders Codebase
Team Members: Junaid Rehman, Jorge Filipe Penacho Rifana, Jusmithan Kanesan
Description: Space Invaders game featuring regular aliens, a single tough multi-hit enemy (15 health),
             scoring system (10 pts for regular, 100 pts for strong), continuous shooting, barriers, 
             and a Game Over/Replay screen.
"""

import random
import pygame

# Initialize Pygame modules
pygame.init()

# --- SCREEN SETUP & CONSTANTS ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Space Invaders - COM4008 Assignment")

# Define RGB colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
ORANGE = (255, 128, 0)  # Color for the single strong elite enemy
YELLOW = (255, 255, 0)

# Control game frame rate (FPS)
clock = pygame.time.Clock()


# =============================================================================
# 1. SINGLE STRONG ELITE ENEMY CLASS (Boss with high health and 100 pts reward)
# =============================================================================
class StrongAlien(pygame.sprite.Sprite):
  "" "Represents a single strong orange enemy that takes 15 hits to destroy." ""

  def __init__(self, x, y):
    super().__init__()
    self.width = 40
    self.height = 30
    self.image = pygame.Surface((self.width, self.height))
    self.image.fill(ORANGE)  # Orange color to make it stand out
    self.rect = self.image.get_rect()
    self.rect.x = x
    self.rect.y = y
    self.health = 15  # Tough boss: Takes 15 hits to defeat!

  def hit(self):
    """Reduces health by 1 when hit, and destroys the enemy when health reaches 0."""
    self.health -= 1
    if self.health <= 0:
      self.kill()


# =============================================================================
# 2. REGULAR ALIEN FLEET CLASS
# =============================================================================
class Alien(pygame.sprite.Sprite):
  "" "Represents a standard alien invader in the fleet." ""

  def __init__(self, x, y, alien_type):
    super().__init__()
    self.type = alien_type
    self.width = 40
    self.height = 30
    self.image = pygame.Surface((self.width, self.height))

    # Assign different colors based on alien row type
    if alien_type == 1:
      self.image.fill((200, 50, 50))  # Red
    elif alien_type == 2:
      self.image.fill((50, 200, 50))  # Green
    else:
      self.image.fill((50, 50, 200))  # Blue

    self.rect = self.image.get_rect()
    self.rect.x = x
    self.rect.y = y


# =============================================================================
# 3. BULLET CLASS (Handles both player and enemy bullets)
# =============================================================================
class Bullet(pygame.sprite.Sprite):
  "" "Handles movement for bullets fired by the player or aliens." ""

  def __init__(self, x, y, speed, color=WHITE):
    super().__init__()
    self.image = pygame.Surface((4, 12))
    self.image.fill(color)
    self.rect = self.image.get_rect()
    self.rect.centerx = x
    self.rect.bottom = y
    self.speed = speed  # Negative moves up, Positive moves down

  def update(self):
    """Moves the bullet and deletes it if it goes off-screen."""
    self.rect.y += self.speed
    if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
      self.kill()


# =============================================================================
# 4. DESTRUCTIBLE BARRIERS CLASS
# =============================================================================
class BarrierBlock(pygame.sprite.Sprite):
  "" "Represents a small block of a green defensive shield." ""

  def __init__(self, x, y):
    super().__init__()
    self.width = 10
    self.height = 10
    self.image = pygame.Surface((self.width, self.height))
    self.image.fill(GREEN)
    self.rect = self.image.get_rect()
    self.rect.x = x
    self.rect.y = y
    self.health = 3  # Takes 3 hits before breaking

  def hit(self):
    """Darkens the block color when hit, and destroys it after 3 hits."""
    self.health -= 1
    if self.health == 2:
      self.image.fill((0, 180, 0))  # Medium green
    elif self.health == 1:
      self.image.fill((0, 100, 0))  # Dark green
    else:
      self.kill()


def create_barriers():
  """Generates 4 protective green barriers at the bottom."""
  barriers = pygame.sprite.Group()
  barrier_startX = [100, 300, 500, 700]
  for bx in barrier_startX:
    for row in range(4):
      for col in range(8):
        block = BarrierBlock(bx + col * 10, 450 + row * 10)
        barriers.add(block)
  return barriers


# =============================================================================
# 5. PLAYER (DEFENDER) CLASS
# =============================================================================
class Defender(pygame.sprite.Sprite):
  "" "Represents the player's ship at the bottom of the screen." ""

  def __init__(self):
    super().__init__()
    self.image = pygame.Surface((50, 30))
    self.image.fill(WHITE)
    self.rect = self.image.get_rect()
    self.rect.centerx = SCREEN_WIDTH // 2
    self.rect.bottom = SCREEN_HEIGHT - 30
    self.speed = 6
    self.lives = 3  # Player starts with 3 lives

  def update(self):
    """Moves the player left or right using arrow keys within screen bounds."""
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and self.rect.left > 0:
      self.rect.x -= self.speed
    if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
      self.rect.x += self.speed

  def respawn(self):
    """Resets player position to the middle after losing a life."""
    self.rect.centerx = SCREEN_WIDTH // 2


# =============================================================================
# 6. MAIN GAME LOOP FUNCTION
# =============================================================================
def run_game():
  player = Defender()
  player_group = pygame.sprite.GroupSingle(player)

  bullets = pygame.sprite.Group()
  alien_bullets = pygame.sprite.Group()
  aliens = pygame.sprite.Group()
  strong_aliens = pygame.sprite.Group()

  # Create JUST ONE Strong Enemy positioned at the top center
  single_strong_alien = StrongAlien(SCREEN_WIDTH // 2 - 20, 35)
  strong_aliens.add(single_strong_alien)

  # Create regular alien fleet below the strong enemy
  for row in range(5):
    for col in range(10):
      alien_type = 1 if row == 0 else (2 if row in [1, 2] else 3)
      alien = Alien(100 + col * 60, 90 + row * 40, alien_type)
      aliens.add(alien)

  barriers = create_barriers()

  alien_direction = 1  # 1 = Moving Right, -1 = Moving Left
  alien_move_counter = 0
  score = 0  # Initialize score tracker

  running = True
  game_over_state = False
  game_message = ""

  while running:
    clock.tick(60)  # Run at 60 frames per second

    # --- EVENT HANDLING ---
    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        return False
      elif event.type == pygame.KEYDOWN:
        if game_over_state:
          # Options on the Game Over / Victory screen
          if event.key == pygame.K_r:
            return True  # Restart game
          elif event.key == pygame.K_q:
            return False  # Quit game
        else:
          # Continuous shooting when Spacebar is pressed
          if event.key == pygame.K_SPACE:
            bullet = Bullet(
                player.rect.centerx, player.rect.top, -8, (255, 255, 0)
            )
            bullets.add(bullet)

    if not game_over_state:
      # Update positions of player and bullets
      player_group.update()
      bullets.update()
      alien_bullets.update()

      # Track total remaining enemies (Regular + Single Strong Enemy)
      total_aliens = len(aliens) + len(strong_aliens)

      # Check for Victory condition
      if total_aliens == 0:
        game_over_state = True
        game_message = f"VICTORY! FINAL SCORE: {score}"

      if total_aliens > 0:
        # Dynamic speed scaling: fewer enemies left = faster movement speed
        move_delay = max(5, total_aliens * 2)
        alien_move_counter += 1

        if alien_move_counter >= move_delay:
          alien_move_counter = 0
          hit_edge = False

          # Combine all active enemies to check screen boundaries safely as a single group
          all_enemies = list(aliens) + list(strong_aliens)

          # First check if any enemy is about to hit the screen boundaries
          for enemy in all_enemies:
            if (
                enemy.rect.right >= SCREEN_WIDTH - 15 and alien_direction > 0
            ) or (enemy.rect.left <= 15 and alien_direction < 0):
              hit_edge = True
              break

          if hit_edge:
            # Reverse direction and step down for ALL enemies simultaneously
            alien_direction *= -1
            for enemy in all_enemies:
              enemy.rect.y += 15
          else:
            # Move all enemies horizontally in the current direction
            for enemy in all_enemies:
              enemy.rect.x += alien_direction * 10

        # Random enemy firing mechanism
        if random.random() < 0.03 and total_aliens > 0:
          all_active_aliens = aliens.sprites() + strong_aliens.sprites()
          if all_active_aliens:
            shooting_alien = random.choice(all_active_aliens)
            abtn = Bullet(
                shooting_alien.rect.centerx,
                shooting_alien.rect.bottom,
                5,
                (255, 50, 50),
            )
            alien_bullets.add(abtn)

      # --- COLLISION DETECTION ---
      for bullet in bullets:
        # Player bullets hitting regular aliens (instant kill + 10 points)
        hit_regular = pygame.sprite.spritecollide(bullet, aliens, True)
        if hit_regular:
          bullet.kill()
          score += len(hit_regular) * 10

        # Player bullets hitting the single strong enemy (multi-hit health reduction)
        hit_strong = pygame.sprite.spritecollide(bullet, strong_aliens, False)
        if hit_strong:
          bullet.kill()
          for sa in hit_strong:
            sa.hit()
            # If the strong enemy's health hits 0, it dies and awards 100 bonus points!
            if sa.health <= 0:
              score += 100

        # Player bullets hitting green barriers
        hit_barriers = pygame.sprite.spritecollide(bullet, barriers, False)
        if hit_barriers:
          bullet.kill()
          for b in hit_barriers:
            b.hit()

      for abtn in alien_bullets:
        # Alien bullets hitting green barriers
        hit_barriers = pygame.sprite.spritecollide(abtn, barriers, False)
        if hit_barriers:
          abtn.kill()
          for b in hit_barriers:
            b.hit()

        # Alien bullets hitting the player ship
        if pygame.sprite.spritecollide(abtn, player_group, False):
          abtn.kill()
          player.lives -= 1
          player.respawn()
          # Check for Loss condition (Out of lives)
          if player.lives <= 0:
            game_over_state = True
            game_message = f"GAME OVER - FINAL SCORE: {score}"

    # --- DRAWING / RENDERING TO SCREEN ---
    screen.fill(BLACK)  # Clear screen with black background

    if not game_over_state:
      player_group.draw(screen)
      bullets.draw(screen)
      alien_bullets.draw(screen)
      aliens.draw(screen)
      strong_aliens.draw(screen)  # Draw the single strong top enemy
      barriers.draw(screen)

      # Render HUD text (Lives, Score, and Enemies remaining)
      font = pygame.font.SysFont(None, 24)
      lives_text = font.render(f"Lives: {player.lives}", True, WHITE)
      score_text = font.render(f"Score: {score}", True, YELLOW)
      aliens_text = font.render(f"Enemies Left: {total_aliens}", True, WHITE)

      screen.blit(lives_text, (20, 20))
      screen.blit(score_text, (120, 20))
      screen.blit(aliens_text, (220, 20))
    else:
      # Render Game Over / Victory screen menu
      font_large = pygame.font.SysFont(None, 40)
      font_small = pygame.font.SysFont(None, 30)

      msg_surface = font_large.render(game_message, True, YELLOW)
      prompt_surface = font_small.render(
          "Press [R] to Replay or [Q] to Exit", True, WHITE
      )

      screen.blit(
          msg_surface,
          (SCREEN_WIDTH // 2 - msg_surface.get_width() // 2, SCREEN_HEIGHT / 2 - 40),
      )
      screen.blit(
          prompt_surface,
          (
              SCREEN_WIDTH // 2 - prompt_surface.get_width() // 2,
              SCREEN_HEIGHT / 2 + 20,
          ),
      )

    pygame.display.flip()

  pygame.quit()


def main():
  """Handles restarting the application loop cleanly."""
  while True:
    should_restart = run_game()
    if not should_restart:
      break


if __name__ == "__main__":
  main()