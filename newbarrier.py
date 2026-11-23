"""
space_game.py - Alien Space Shooter with destructible barriers.

Updated version of the team game. New in this version:
- Four green destructible barriers (barrier.py) that diminish every time
  they are shot by BOTH the player's bullets and the invaders' bullets.
- Asset loading with fallback shapes, so the game runs even if the
  image/sound files are missing (e.g. on a teammate's laptop or GitHub CI).

Original game code by the team; barrier requirement implemented by
<your name here>.
"""

import pygame
import random

from barrier import Barrier

pygame.init()

# ----------------------------
# Window setup
# ----------------------------
WIDTH, HEIGHT = 800, 600
WINDOW = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Alien Space Shooter")


# ----------------------------
# Load images (with safe fallbacks)
# ----------------------------
def load_image(filename, size, fallback_colour):
    """Try to load an image; if it is missing, use a coloured box instead.

    This stops the game crashing when the assets folder is not present,
    which makes testing on other machines much easier.
    """
    for path in (filename, "assets/" + filename):
        try:
            img = pygame.image.load(path)
            return pygame.transform.scale(img, (size, size))
        except (pygame.error, FileNotFoundError):
            pass
    img = pygame.Surface((size, size))
    img.fill(fallback_colour)
    return img


def load_sound(filename):
    """Try to load a sound effect; return None if it is missing."""
    for path in (filename, "assets/" + filename):
        try:
            return pygame.mixer.Sound(path)
        except (pygame.error, FileNotFoundError):
            pass
    return None


SPACESHIP_IMAGE = load_image("Spaceship.png", 70, (0, 150, 255))
ENEMY_IMAGE = load_image("Enimey.png", 50, (255, 0, 0))
BOOST_IMAGE = load_image("Battery.png", 50, (255, 255, 0))
BACKGROUND_IMAGE = load_image("Background.png", WIDTH, (10, 10, 40))
BACKGROUND_IMAGE = pygame.transform.scale(BACKGROUND_IMAGE, (WIDTH, HEIGHT))

SHOOT_SOUND = load_sound("clean-machine-gun-burst-98224 (2).mp3")
BOOST_SOUND = SHOOT_SOUND


def play(sound):
    """Play a sound only if it loaded correctly."""
    if sound:
        sound.play()


clock = pygame.time.Clock()


# ----------------------------
# Classes
# ----------------------------
class Spaceship:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 100
        self.width = 70
        self.height = 70
        self.speed = 5
        self.hit_count = 0

    def move(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width:
            self.x += self.speed
        if keys[pygame.K_UP] and self.y > 0:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y < HEIGHT - self.height:
            self.y += self.speed

    def draw(self):
        WINDOW.blit(SPACESHIP_IMAGE, (self.x, self.y))


class PlayerBullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 10
        self.width = 5
        self.height = 10

    def move(self):
        self.y -= self.speed

    def draw(self):
        pygame.draw.rect(WINDOW, (0, 255, 0), (self.x, self.y, self.width, self.height))


class Enemy:
    def __init__(self):
        self.x = random.randint(50, WIDTH - 50)
        self.y = -50
        self.speed = random.randint(1, 3)
        self.bullets = []

    def move(self):
        self.y += self.speed
        if random.random() < 0.02:
            self.bullets.append(EnemyBullet(self.x + 20, self.y + 50))

    def draw(self):
        WINDOW.blit(ENEMY_IMAGE, (self.x, self.y))


class EnemyBullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 7
        self.width = 5
        self.height = 10

    def move(self):
        self.y += self.speed

    def draw(self):
        pygame.draw.rect(WINDOW, (255, 0, 0), (self.x, self.y, self.width, self.height))


class Boost:
    def __init__(self):
        self.x = random.randint(50, WIDTH - 50)
        self.y = -50
        self.speed = 4

    def move(self):
        self.y += self.speed

    def draw(self):
        WINDOW.blit(BOOST_IMAGE, (self.x, self.y))


# ----------------------------
# Helper functions
# ----------------------------
def collide(a, b):
    return (
        a.x < b.x + getattr(b, 'width', 50) and
        a.x + a.width > getattr(b, 'x', 0) and
        a.y < b.y + getattr(b, 'height', 50) and
        a.y + a.height > getattr(b, 'y', 0)
    )


def bullet_hits_barrier(bullet, barriers):
    """Check a bullet against every barrier.

    Returns True if the bullet struck a barrier (the bullet should then
    be removed). Works for both player bullets and enemy bullets, which
    is what makes the barriers diminish when shot by both sides.
    """
    for barrier in barriers:
        if barrier.hit_by(bullet):
            return True
    return False


def draw_button(text, x, y, w, h, color, text_color):
    pygame.draw.rect(WINDOW, color, (x, y, w, h))
    font = pygame.font.SysFont(None, 36)
    label = font.render(text, True, text_color)
    WINDOW.blit(label, (x + (w - label.get_width()) // 2, y + (h - label.get_height()) // 2))


def make_barriers():
    """Create the four green barriers spread evenly across the screen.

    They sit just above the player's usual position, so bullets from
    BOTH sides have to pass through them.
    """
    barriers = []
    for i in range(4):
        x = 70 + i * 210      # 70, 280, 490, 700
        y = HEIGHT - 170
        barriers.append(Barrier(x, y))
    return barriers


# ----------------------------
# Main Game Function
# ----------------------------
def main():
    spaceship = Spaceship()
    enemies = []
    boosts = []
    player_bullets = []
    barriers = make_barriers()          # NEW: the four destructible barriers

    score = 0
    lives = 3

    speed_boost_timer = 0
    shooting_speed_timer = 0

    double_ship_active = False
    double_ship_timer = 0  # frames left for double ship

    running = True
    game_over = False
    shoot_cooldown = 0

    SPAWN_EVENT = pygame.USEREVENT + 1
    pygame.time.set_timer(SPAWN_EVENT, 1000)

    while running:
        clock.tick(60)
        WINDOW.blit(BACKGROUND_IMAGE, (0, 0))

        keys = pygame.key.get_pressed()

        # --------------- Shooting ---------------
        if keys[pygame.K_SPACE] and shoot_cooldown == 0 and not game_over:
            if double_ship_active:
                # bullet from left ship
                player_bullets.append(PlayerBullet(spaceship.x + 10, spaceship.y))
                # bullet from right ship
                player_bullets.append(PlayerBullet(spaceship.x + spaceship.width - 15, spaceship.y))
            else:
                # normal single bullet from center
                player_bullets.append(
                    PlayerBullet(spaceship.x + spaceship.width // 2 - 2, spaceship.y)
                )

            play(SHOOT_SOUND)
            shoot_cooldown = 15 if shooting_speed_timer == 0 else 7

        if shoot_cooldown > 0:
            shoot_cooldown -= 1

        # --------------- Events ---------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == SPAWN_EVENT and not game_over:
                enemies.append(Enemy())
                if random.random() < 0.1:
                    boosts.append(Boost())
            if game_over and event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if 300 <= mx <= 500 and 300 <= my <= 360:
                    main()
                    return
                if 300 <= mx <= 500 and 380 <= my <= 440:
                    running = False

        if not game_over:
            spaceship.move()

            # --------------- Timers ---------------
            if speed_boost_timer > 0:
                speed_boost_timer -= 1
                if speed_boost_timer == 0:
                    spaceship.speed = 5

            if shooting_speed_timer > 0:
                shooting_speed_timer -= 1

            if double_ship_timer > 0:
                double_ship_timer -= 1
                if double_ship_timer == 0:
                    double_ship_active = False

            # --------------- Barriers: move nothing, just draw ---------------
            # Barriers are static; they only change when they get shot.
            for barrier in barriers:
                barrier.draw(WINDOW)

            # --------------- Player bullets ---------------
            for bullet in player_bullets[:]:
                bullet.move()

                # NEW: player bullets damage the barriers too.
                # A defender hiding behind their own barrier will wear it
                # away by firing through it - just like the original game.
                if bullet_hits_barrier(bullet, barriers):
                    player_bullets.remove(bullet)
                    continue

                for enemy in enemies[:]:
                    if collide(bullet, enemy):
                        enemies.remove(enemy)
                        if bullet in player_bullets:
                            player_bullets.remove(bullet)
                        score += 1
                        break

                if bullet.y < 0 and bullet in player_bullets:
                    player_bullets.remove(bullet)

                if bullet in player_bullets:
                    bullet.draw()

            # --------------- Enemies + enemy bullets ---------------
            for enemy in enemies[:]:
                enemy.move()
                enemy.draw()
                for bullet in enemy.bullets[:]:
                    bullet.move()

                    # NEW: invader bullets also damage the barriers, so the
                    # barriers diminish when shot by BOTH sides.
                    if bullet_hits_barrier(bullet, barriers):
                        enemy.bullets.remove(bullet)
                        continue

                    if collide(spaceship, bullet):
                        spaceship.hit_count += 1
                        enemy.bullets.remove(bullet)
                        if spaceship.hit_count >= 15:
                            lives -= 1
                            spaceship.hit_count = 0
                    elif bullet.y > HEIGHT and bullet in enemy.bullets:
                        enemy.bullets.remove(bullet)

                    if bullet in enemy.bullets:
                        bullet.draw()

                if enemy.y > HEIGHT and enemy in enemies:
                    enemies.remove(enemy)

            # --------------- Boosts ---------------
            for boost in boosts[:]:
                boost.move()
                boost.draw()
                if collide(spaceship, boost):
                    # speed boost
                    spaceship.speed = 8
                    speed_boost_timer = 180  # 3s
                    shooting_speed_timer = 180

                    # double ship for about 5 seconds (60 * 5)
                    double_ship_active = True
                    double_ship_timer = 60 * 5

                    play(BOOST_SOUND)
                    boosts.remove(boost)
                elif boost.y > HEIGHT and boost in boosts:
                    boosts.remove(boost)

            # --------------- Draw ships ---------------
            spaceship.draw()

            if double_ship_active:
                second_ship_x = spaceship.x + spaceship.width + 20
                if second_ship_x + spaceship.width <= WIDTH:
                    WINDOW.blit(SPACESHIP_IMAGE, (second_ship_x, spaceship.y))

            # --------------- UI ---------------
            font = pygame.font.SysFont(None, 36)
            score_text = font.render(f"Score: {score}", True, (255, 255, 0))
            lives_text = font.render(f"Lives: {lives}", True, (255, 0, 0))
            WINDOW.blit(score_text, (10, 10))
            WINDOW.blit(lives_text, (10, 40))

            # NEW: show how much of the barriers is left, useful for testing
            total_blocks = sum(b.blocks_remaining() for b in barriers)
            barrier_text = font.render(f"Barrier: {total_blocks}", True, (0, 200, 0))
            WINDOW.blit(barrier_text, (10, 70))

            font_small = pygame.font.SysFont(None, 28)
            if speed_boost_timer > 0:
                boost_text = font_small.render("Speed Boost!", True, (0, 255, 255))
                WINDOW.blit(boost_text, (WIDTH - 170, 10))
            if double_ship_active:
                ds_text = font_small.render("Double Ship!", True, (0, 255, 0))
                WINDOW.blit(ds_text, (WIDTH - 170, 40))

            if lives <= 0:
                game_over = True

        else:
            # Game over screen
            font = pygame.font.SysFont(None, 72)
            over_text = font.render("GAME OVER!", True, (255, 0, 0))
            WINDOW.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, 200))
            draw_button("REPLAY", 300, 300, 200, 60, (0, 200, 0), (255, 255, 255))
            draw_button("QUIT", 300, 380, 200, 60, (200, 0, 0), (255, 255, 255))

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()