import pygame
from pygame import mixer
from pygame.locals import *
import random
import math


pygame.mixer.pre_init(44100, -16, 2, 512)
mixer.init()
pygame.init()


#define fps
clock = pygame.time.Clock()
fps = 60

#define window
screen_width = 800
screen_height = 600

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Space Invanders')


#define fonts
font30 = pygame.font.SysFont('Constantia', 30)
font40 = pygame.font.SysFont('Constantia', 40)

#Load background music
pygame.mixer.music.load("img/bg_music.wav")
pygame.mixer.music.set_volume(0.3)
pygame.mixer.music.play(-1)

#load sounds
#explosion sound effects
explosion_fx = pygame.mixer.Sound("img/explosion.wav")
explosion_fx.set_volume(0.25)

explosion2_fx = pygame.mixer.Sound("img/explosion2.wav")
explosion2_fx.set_volume(0.25)
#Player shooting sound effect
laser_fx = pygame.mixer.Sound("img/laser.wav")
laser_fx.set_volume(0.25)

# Boss laser sound effects
boss_charge_fx = pygame.mixer.Sound("img/boss_charge.wav")
boss_charge_fx.set_volume(0.4)

boss_laser_fx = pygame.mixer.Sound("img/boss_laser.wav")
boss_laser_fx.set_volume(0.4)


#define game variables
rows = 5
cols = 5
alien_direction = 1
alien_speed = 1
alien_drop = 20
alien_cooldown = 1000 #bullet cooldown in milliseconds
last_alien_shot = pygame.time.get_ticks()
tracking_alien_cooldown = 1200
last_tracking_alien_shot = pygame.time.get_ticks()
countdown = 3
last_count = pygame.time.get_ticks()
#0 is not a game over, 1 means player has won, -1 means player has lost
game_over = 0 
boss_spawned = False
boss_music_started = False
boss_music_playing = False
boss_cooldown = 800
last_boss_shot = pygame.time.get_ticks()



#define colours
red = (255, 0, 0)
green = (0, 255, 0)
white = (255, 255, 255)



#load image
bg = pygame.image.load("img/bg.png")

def draw_bg():
    screen.blit(bg, (0, 0))


#define function for creating text
def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))



#create spaceship class
class Spaceship(pygame.sprite.Sprite):
    def __init__(self, x, y, health):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("img/spaceship.png")
        self.image = pygame.transform.smoothscale(self.image, (50, 50))
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]
        self.lives = health
        self.last_shot = pygame.time.get_ticks()
        


    def update(self):
        #set movement speed
        speed = 8
        #set a cooldown variable
        cooldown = 500 #milliseconds
        game_over = 0
    

        
        if pygame.sprite.spritecollide(spaceship, alien_group, True):
            spaceship.lives -= 1
            explosion2_fx.play()
            #reduce spaceship health
            explosion = Explosion(self.rect.centerx, self.rect.centery, 1)
            explosion_group.add(explosion)


        #get key press
        key = pygame.key.get_pressed()
        if key[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= speed
        if key[pygame.K_RIGHT] and self.rect.right < screen_width:
            self.rect.x += speed

        #record current time
        time_now = pygame.time.get_ticks()
        #shoot
        if key[pygame.K_SPACE] and time_now - self.last_shot > cooldown:
            laser_fx.play()
            bullet = Bullets(self.rect.centerx, self.rect.top)
            bullet_group.add(bullet)
            self.last_shot = time_now


        #update mask
        self.mask = pygame.mask.from_surface(self.image)


        #draw health bar
        if self.lives <=0:
            explosion = Explosion(self.rect.centerx, self.rect.centery, 3)
            explosion_group.add(explosion)
            self.kill()
            game_over = -1
        return game_over



# create Bullets class
class Bullets(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("img/bullet.png")
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]

    def update(self):
        self.rect.y -= 5

        if self.rect.bottom < 0:
            self.kill()
            return

        # Collision with barriers
        hit_barriers = pygame.sprite.spritecollide(self, barrier_group, False)

        if hit_barriers:
            hit_barriers[0].damage()
            self.kill()
            return

        # Collision with regular aliens
        if pygame.sprite.spritecollide(self, alien_group, True):
            self.kill()
            explosion_fx.play()
            explosion = Explosion(self.rect.centerx, self.rect.centery, 2)
            explosion_group.add(explosion)

        # Collision with tracking alien
        elif pygame.sprite.spritecollide(self, tracking_alien_group, False):

            self.kill()

            tracking_alien = tracking_alien_group.sprites()[0]
            tracking_alien.health -= 1

            # Destroy tracking alien after 3 hits
            if tracking_alien.health <= 0:
                explosion_fx.play()

                explosion = Explosion(tracking_alien.rect.centerx,tracking_alien.rect.centery,3)
                explosion_group.add(explosion)
                tracking_alien.kill()
                
        # Collision with boss
        elif pygame.sprite.spritecollide(self, boss_group, False):

            self.kill()

            boss = boss_group.sprites()[0]
            boss.health -= 1

            if boss.health <= 0:
                explosion_fx.play()

                explosion = Explosion(
                    boss.rect.centerx,
                    boss.rect.centery,
                    3
                )

                explosion_group.add(explosion)
                boss.kill()


class BarrierBlock(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)

        self.health = 3
        self.image = pygame.Surface((10, 10))
        self.image.fill(green)

        self.rect = self.image.get_rect()
        self.rect.topleft = [x, y]

    def damage(self):
        self.health -= 1

        # Change colour depending on remaining health
        if self.health == 2:
            self.image.fill((150, 255, 150))
        elif self.health == 1:
            self.image.fill((100, 150, 100))

        # Destroy block when health reaches zero
        if self.health <= 0:
            self.kill()



#create Aliens class
class Aliens(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("img/alien" + str(random.randint(1, 5)) + ".png")
        self.image = pygame.transform.smoothscale(self.image, (50, 50))
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]


    def update(self):
        self.rect.x += self.move_direction
        self.move_counter += 1
        if abs(self.move_counter) > 300:
            self.move_direction *= -1
            self.move_counter *= self.move_direction


class Tracking_Alien(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("img/alien6.png")
        self.image = pygame.transform.smoothscale(self.image, (60, 60))
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]
        self.speed = 3
        self.health = 3

    def update(self):


        player_x = spaceship.rect.centerx
        alien_x = self.rect.centerx

    # Move right if the player is to the right
        if player_x > alien_x:
            self.rect.x += self.speed

    # Move left if the player is to the left
        elif player_x < alien_x:
            self.rect.x -= self.speed

        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > screen_width:
            self.rect.right = screen_width
                  
#create Alien Bullets class
class Alien_Bullets(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("img/alien_bullet.png")
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]

    def update(self):
        self.rect.y += 2
        if self.rect.top > screen_height:
            self.kill()
        # Collision with barriers
        hit_barriers = pygame.sprite.spritecollide(self, barrier_group, False)
        if hit_barriers:
            hit_barriers[0].damage()
            self.kill()
            return
        if pygame.sprite.spritecollide(self, spaceship_group, False, pygame.sprite.collide_mask):
            self.kill()
            explosion2_fx.play()
            #reduce spaceship health
            spaceship.lives -= 1
            explosion = Explosion(self.rect.centerx, self.rect.centery, 1)
            explosion_group.add(explosion)

class Boss(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)

        self.image = pygame.image.load("img/boss.png")
        self.image = pygame.transform.smoothscale(self.image, (140, 100))
        self.image = pygame.transform.rotate(self.image, 180)

        self.rect = self.image.get_rect()
        self.rect.center = [x, y]

        self.health = 30
        self.speed = 2

        # Boss attack phases
        self.phase = "arrival"
        self.phase_start = pygame.time.get_ticks()

    def update(self):
        time_now = pygame.time.get_ticks()

        # Phase 1: Boss enters the screen
        if self.phase == "arrival":
            self.rect.y += self.speed

            if self.rect.centery >= 100:
                self.rect.centery = 100
                self.phase = "circle"
                self.phase_start = time_now

        # Phase 2: Circular bullet attack
        elif self.phase == "circle":
            if time_now - self.phase_start >= 5000:
                self.phase = "chase"

        # Phase 3: Boss follows the player horizontally
        # while moving towards the middle of the screen vertically
        elif self.phase == "chase":
            player_x = spaceship.rect.centerx
            middle_y = screen_height // 2

            # Calculate distance to the target position
            dx = player_x - self.rect.centerx
            dy = middle_y - self.rect.centery

            # Move horizontally towards the player
            if abs(dx) <= self.speed:
                self.rect.centerx = player_x
            elif dx > 0:
                self.rect.x += self.speed
            else:
                self.rect.x -= self.speed

            # Move vertically towards the middle of the screen
            if abs(dy) <= self.speed:
                self.rect.centery = middle_y
            elif dy > 0:
                self.rect.y += self.speed
            else:
                self.rect.y -= self.speed

            # Only begin warning when both positions are reached
            if (abs(self.rect.centerx - player_x) <= self.speed and
                    abs(self.rect.centery - middle_y) <= self.speed):

                self.rect.centerx = player_x
                self.rect.centery = middle_y

                boss_charge_fx.play()
                self.phase = "warning"
                self.phase_start = time_now


        # Phase 4: Warning before beam attack
        elif self.phase == "warning":
            if time_now - self.phase_start >= 1200:
                # Play laser firing sound
                boss_laser_fx.play()
                self.phase = "beam"
                self.phase_start = time_now

        # Phase 5: Beam attack
        elif self.phase == "beam":
            if time_now - self.phase_start >= 2500:
                self.phase = "circle"
                self.phase_start = time_now

class Boss_Bullets(pygame.sprite.Sprite):
    def __init__(self, x, y, angle):
        pygame.sprite.Sprite.__init__(self)

        self.image = pygame.Surface((12, 12), pygame.SRCALPHA)
        pygame.draw.circle(self.image, red, (6, 6), 6)

        self.rect = self.image.get_rect()
        self.rect.center = [x, y]

        # Calculate bullet direction
        self.speed = 3
        self.velocity_x = math.cos(math.radians(angle)) * self.speed
        self.velocity_y = math.sin(math.radians(angle)) * self.speed

    def update(self):
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y

        # Remove bullets that leave the screen
        if (self.rect.right < 0 or self.rect.left > screen_width or self.rect.bottom < 0 or self.rect.top > screen_height):
            self.kill()
            return

        # Collision with barriers
        hit_barriers = pygame.sprite.spritecollide(self, barrier_group, False)

        if hit_barriers:
            hit_barriers[0].damage()
            self.kill()
            return

        # Collision with player
        if pygame.sprite.spritecollide(
                self, spaceship_group, False, pygame.sprite.collide_mask):

            self.kill()
            explosion2_fx.play()
            spaceship.lives -= 1

            explosion = Explosion(self.rect.centerx,self.rect.centery,1)
            explosion_group.add(explosion)
            

class Boss_Beam(pygame.sprite.Sprite):
    def __init__(self, boss):
        pygame.sprite.Sprite.__init__(self)

        self.boss = boss
        self.width = 100
        self.height = screen_height - boss.rect.bottom

        self.image = pygame.Surface((self.width, self.height),pygame.SRCALPHA)

        self.rect = self.image.get_rect()
        self.rect.midtop = (boss.rect.centerx, boss.rect.bottom)

        self.hit_player = False
        self.animation_timer = 0

    def update(self):

        # Keep the beam aligned with the boss
        self.rect.midtop = (self.boss.rect.centerx,self.boss.rect.bottom)

        # Advance animation
        self.animation_timer += 1

        # Create a fresh transparent surface
        self.image = pygame.Surface((self.width, self.height),pygame.SRCALPHA)

        # Calculate pulsing animation
        pulse = (math.sin(self.animation_timer * 0.15) + 1) / 2

        # Animate colour brightness
        red_alpha = int(70 + pulse * 120)
        orange_alpha = int(90 + pulse * 140)
        white_alpha = int(150 + pulse * 105)

        # Animate orange section width
        orange_width = int(50 + pulse * 20)
        orange_x = (self.width - orange_width) // 2

        # Animate white centre width
        white_width = int(10 + pulse * 15)
        white_x = (self.width - white_width) // 2

        # Draw outer red beam
        pygame.draw.rect(self.image,(255, 0, 0, red_alpha),(0, 0, self.width, self.height))

        # Draw pulsing orange section
        pygame.draw.rect(self.image,(255, 100, 0, orange_alpha),(orange_x, 0, orange_width, self.height))

        # Draw pulsing white centre
        pygame.draw.rect(self.image,(255, 255, 255, white_alpha),(white_x, 0, white_width, self.height))

        # Create moving energy waves
        for i in range(0, self.height + 35, 35):

            wave_y = (i + self.animation_timer * 6) % self.height

            wave_pulse = (math.sin((self.animation_timer + i) * 0.2) + 1) / 2

            wave_alpha = int(80 + wave_pulse * 175)

            pygame.draw.line(self.image,(255, 220, 150, wave_alpha),(10, wave_y),(90, wave_y),3)

        # Destroy barriers inside the beam
        pygame.sprite.spritecollide(self, barrier_group, True)

        # Destroy aliens inside the beam
        pygame.sprite.spritecollide(self, alien_group, True)

        pygame.sprite.spritecollide(self, tracking_alien_group, True)

        # Destroy bullets inside the beam
        pygame.sprite.spritecollide(self, alien_bullet_group, True)

        pygame.sprite.spritecollide(self, boss_bullet_group, True)

        pygame.sprite.spritecollide(self, bullet_group, True)

        # Damage player only once per beam attack
        if not self.hit_player:
            if pygame.sprite.spritecollide(self, spaceship_group, False):
                self.hit_player = True
                spaceship.lives -= 1

                explosion2_fx.play()

                explosion = Explosion(spaceship.rect.centerx,spaceship.rect.centery,1)

                explosion_group.add(explosion)







#create Explosion class
class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y, size):
        pygame.sprite.Sprite.__init__(self)
        self.images = []
        for num in range(1, 6):
            img = pygame.image.load(f"img/exp{num}.png")
            if size == 1:
                img = pygame.transform.scale(img, (20, 20))
            if size == 2:
                img = pygame.transform.scale(img, (40, 40))
            if size == 3:
                img = pygame.transform.scale(img, (160, 160))
            #add the image to the list
            self.images.append(img)
        self.index = 0
        self.image = self.images[self.index]
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]
        self.counter = 0


    def update(self):
        explosion_speed = 3
        #update explosion animation
        self.counter += 1

        if self.counter >= explosion_speed and self.index < len(self.images) - 1:
            self.counter = 0
            self.index += 1
            self.image = self.images[self.index]

        #if the animation is complete, delete explosion
        if self.index >= len(self.images) - 1 and self.counter >= explosion_speed:
            self.kill()




#create sprite groups
spaceship_group = pygame.sprite.Group()
bullet_group = pygame.sprite.Group()
alien_group = pygame.sprite.Group()
alien_bullet_group = pygame.sprite.Group()
explosion_group = pygame.sprite.Group()
tracking_alien_group = pygame.sprite.Group()
barrier_group = pygame.sprite.Group()
boss_group = pygame.sprite.Group()
boss_bullet_group = pygame.sprite.Group()
boss_beam_group = pygame.sprite.Group()

def create_aliens():
    #generate aliens
    for row in range(rows):
        for item in range(cols):
            alien = Aliens(100 + item * 100, 100 + row * 70)
            alien_group.add(alien)

create_aliens()

def create_barriers():

    barrier_positions = [70, 270, 470, 670]

    for barrier_x in barrier_positions:
        for row in range(4):
            for col in range(8):

                block_x = barrier_x + col * 11
                block_y = 440 + row * 11

                block = BarrierBlock(block_x, block_y)
                barrier_group.add(block)

create_barriers()


def update_alien_formation():
    global alien_direction

    # Check if any alien is about to reach the screen edge
    for alien in alien_group:
        if alien.rect.right + alien_speed * alien_direction >= screen_width or alien.rect.left + alien_speed * alien_direction <= 0:

            # Reverse the formation direction
            alien_direction *= -1

            # Move every alien down
            for alien in alien_group:
                alien.rect.y += alien_drop

            break

    # Move all aliens horizontally together
    for alien in alien_group:
        alien.rect.x += alien_speed * alien_direction

def check_alien_barrier_collision():

    for alien in list(alien_group):

        hit_barriers = pygame.sprite.spritecollide(alien, barrier_group, False)

        if hit_barriers:

            # Create a larger damage area around the alien
            damage_area = alien.rect.inflate(30, 30)

            # Destroy all barrier blocks inside the damage area
            for block in list(barrier_group):
                if damage_area.colliderect(block.rect):
                    block.kill()

            # Destroy the alien
            alien.kill()

            # Play explosion sound
            explosion_fx.play()

            # Create explosion animation
            explosion = Explosion(alien.rect.centerx,alien.rect.centery,2)

            explosion_group.add(explosion)


def increase_alien_speed():
    global alien_speed

    aliens_remaining = len(alien_group)

    if aliens_remaining <= 5:
        alien_speed = 4

    elif aliens_remaining <= 10:
        alien_speed = 3

    elif aliens_remaining <= 15:
        alien_speed = 2

    else:
        alien_speed = 1


#create player
spaceship = Spaceship(int(screen_width / 2), screen_height - 40, 3)
spaceship_group.add(spaceship)

tracking_alien = Tracking_Alien(int(screen_width / 2), 40)
tracking_alien_group.add(tracking_alien)



run = True
while run:

    clock.tick(fps)

    #draw background
    draw_bg()


    if countdown == 0:
        #create random alien bullets
        #record current time
        time_now = pygame.time.get_ticks()
        #shoot
        if time_now - last_alien_shot > alien_cooldown and len(alien_bullet_group) < 5 and len(alien_group) > 0:
            attacking_alien = random.choice(alien_group.sprites())
            alien_bullet = Alien_Bullets(attacking_alien.rect.centerx, attacking_alien.rect.bottom)
            alien_bullet_group.add(alien_bullet)
            last_alien_shot = time_now


        if time_now - last_tracking_alien_shot > tracking_alien_cooldown:

            if len(tracking_alien_group) > 0 and len(alien_bullet_group) < 5:
                tracking_alien = tracking_alien_group.sprites()[0]

                alien_bullet = Alien_Bullets(tracking_alien.rect.centerx,tracking_alien.rect.bottom)

                alien_bullet_group.add(alien_bullet)
                last_tracking_alien_shot = time_now


        #check if all the aliens have been killed
        if (len(alien_group) == 0 and len(tracking_alien_group) == 0 and
                boss_spawned == False):

            boss = Boss(int(screen_width / 2), -60)
            boss_group.add(boss)
            boss_spawned = True

        # Switch to boss music when the boss appears
        if boss_spawned and not boss_music_started:
            pygame.mixer.music.fadeout(1000)
            boss_music_started = True

        # Start boss music after normal music has faded out
        if boss_music_started and not boss_music_playing:
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.load("img/boss_music.wav")
                pygame.mixer.music.set_volume(0.3)
                pygame.mixer.music.play(-1)
                boss_music_playing = True
        

        if game_over == 0:
            #update spaceship
            game_over = spaceship.update()

            # Update sprite groups
            bullet_group.update()
            increase_alien_speed()
            update_alien_formation()
            tracking_alien_group.update()
            alien_bullet_group.update()

            # Update boss
            boss_group.update()
            
            
            # Activate the boss beam during the beam phase
            if len(boss_group) > 0:
                boss = boss_group.sprites()[0]

                if boss.phase == "beam":

                    # Create the beam if it doesn't already exist
                    if len(boss_beam_group) == 0:
                        beam = Boss_Beam(boss)
                        boss_beam_group.add(beam)

                else:
                    # Remove the beam when the attack ends
                    boss_beam_group.empty()

            else:
                # Remove the beam if the boss no longer exists
                boss_beam_group.empty()

            # Update the beam and its collisions
            boss_beam_group.update()

      
            # Boss circular bullet attack
            time_now = pygame.time.get_ticks()

            if (len(boss_group) > 0 and
                    boss_group.sprites()[0].phase == "circle" and time_now - last_boss_shot > boss_cooldown):

                boss = boss_group.sprites()[0]

                # Fire bullets in 12 different directions
                for angle in range(0, 360, 30):
                    boss_bullet = Boss_Bullets(boss.rect.centerx,boss.rect.centery,angle)
                    boss_bullet_group.add(boss_bullet)

                last_boss_shot = time_now

            # Update boss bullets
            boss_bullet_group.update()

            check_alien_barrier_collision()

            # Win only after the boss has been defeated
            if boss_spawned and len(boss_group) == 0:
                game_over = 1
            
            
        
                
        else:
            if game_over == -1:
                draw_text('GAME OVER!', font40, white, int(screen_width / 2 - 100), int(screen_height / 2 + 50))
            if game_over == 1:
                draw_text('YOU WIN!', font40, white, int(screen_width / 2 - 100), int(screen_height / 2 + 50))

    if countdown > 0:
        draw_text('GET READY!', font40, white, int(screen_width / 2 - 110), int(screen_height / 2 + 50))
        draw_text(str(countdown), font40, white, int(screen_width / 2 - 10), int(screen_height / 2 + 100))
        count_timer = pygame.time.get_ticks()
        if count_timer - last_count > 1000:
            countdown -= 1
            last_count = count_timer


    #update explosion group	
    explosion_group.update()


    #draw sprite groups
    barrier_group.draw(screen)
    spaceship_group.draw(screen)
    bullet_group.draw(screen)
    alien_group.draw(screen)
    tracking_alien_group.draw(screen)
    boss_beam_group.draw(screen)
    boss_group.draw(screen)
    # Animated warning before boss beam attack
    if len(boss_group) > 0:
        boss = boss_group.sprites()[0]

        if boss.phase == "warning":

        # Calculate animation pulse
            time_now = pygame.time.get_ticks()
            pulse = (math.sin(time_now * 0.015) + 1) / 2

        # Animate the warning beam width and transparency
            warning_width = int(40 + pulse * 60)
            warning_alpha = int(50 + pulse * 120)

        # Calculate warning beam dimensions
            warning_height = screen_height - boss.rect.bottom

            if warning_height > 0:
                warning_surface = pygame.Surface((warning_width, warning_height),pygame.SRCALPHA)

                # Draw the pulsing red warning beam
                pygame.draw.rect(warning_surface,(255, 0, 0, warning_alpha),(0, 0, warning_width, warning_height))

                # Draw a bright centre line
                pygame.draw.rect(warning_surface,(255, 120, 0, 200),(warning_width // 2 - 3, 0, 6, warning_height))

                # Position warning directly underneath boss
                warning_rect = warning_surface.get_rect()
                warning_rect.midtop = (boss.rect.centerx,boss.rect.bottom)

                screen.blit(warning_surface, warning_rect)
    boss_bullet_group.draw(screen)
    alien_bullet_group.draw(screen)
    explosion_group.draw(screen)
    draw_text('Lives: ' + str(spaceship.lives), font30, white, 10, 10)


    #event handlers
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False


    pygame.display.update()

pygame.quit()