import pygame
import sys
import os
import random

# --- Config ---
SCREEN_WIDTH = 1600
SCREEN_HEIGHT = 600
FPS = 60
PLAYER_SCALE = 2  # scale player 2x

# Colors
WHITE = (255, 255, 255)
BROWN = (139, 69, 19)

# Physics tuning (feel free to tweak)
GRAVITY = 0.9
PLAYER_ACC = 1.2
PLAYER_FRICTION = -0.12
PLAYER_MAX_SPEED = 6
PLAYER_JUMP_V = -16
COYOTE_TIME = 0.12  # seconds
JUMP_BUFFER = 0.12  # seconds
DASH_TIME = 0.18  # seconds

# --- Helpers ---

def load_image(path, fallback_size=(32, 32), convert_alpha=True):
    try:
        img = pygame.image.load(path)
        if convert_alpha:
            img = img.convert_alpha()
        else:
            img = img.convert()
        return img
    except Exception:
        surf = pygame.Surface(fallback_size, pygame.SRCALPHA)
        surf.fill((200, 0, 200))
        return surf


def mask_white(surface):
    # Replace pure white pixels with transparent
    surf = surface.copy().convert_alpha()
    px = pygame.PixelArray(surf)
    white = surf.map_rgb((255, 255, 255))
    try:
        px.replace(white, 0)
    except Exception:
        pass
    del px
    return surf


# --- Game ---

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Platformer')
    clock = pygame.time.Clock()

    cam_x = 0  # Ensure cam_x is defined before use

    # Load assets
    player_img_orig = load_image('player.png', fallback_size=(32, 64))
    pw, ph = player_img_orig.get_size()
    player_img_orig = pygame.transform.scale(player_img_orig, (pw * PLAYER_SCALE, ph * PLAYER_SCALE)).convert_alpha()

    enemy_img_orig = load_image('enemy.png', fallback_size=(32, 32))
    enemy_img_orig = mask_white(enemy_img_orig)

    bg_img = None
    bg_width = SCREEN_WIDTH
    bg_height = SCREEN_HEIGHT
    if os.path.exists('background.png'):
        try:
            bg_img = load_image('background.png', convert_alpha=False)
            bg_width, bg_height = bg_img.get_size()
            if (bg_width, bg_height) != (SCREEN_WIDTH, SCREEN_HEIGHT):
                bg_img = pygame.transform.scale(bg_img, (SCREEN_WIDTH, SCREEN_HEIGHT))
                bg_width, bg_height = bg_img.get_size()
        except Exception:
            bg_img = None

    # Infinite world: repeat background and platforms horizontally
    WORLD_CHUNK_WIDTH = bg_width if bg_img else SCREEN_WIDTH
    NUM_CHUNKS = 100  # how many background/platform chunks to repeat (effectively world width)
    WORLD_WIDTH = WORLD_CHUNK_WIDTH * NUM_CHUNKS

    # Platform detection (find brown pixels) for one chunk
    chunk_platforms = []
    if bg_img:
        def is_brown(c):
            r, g, b = c[:3]
            return r > 100 and g > 40 and b < 110 and (r - g) > 20

        bw, bh = bg_img.get_size()
        for y in range(bh - 1, bh // 2, -1):
            run_start = None
            runs = []
            for x in range(bw):
                if is_brown(bg_img.get_at((x, y))):
                    if run_start is None:
                        run_start = x
                else:
                    if run_start is not None:
                        runs.append((run_start, x - 1))
                        run_start = None
            if run_start is not None:
                runs.append((run_start, bw - 1))
            if runs:
                for sx, ex in runs:
                    rect = pygame.Rect(sx, max(0, y - 20), ex - sx + 1, 20)
                    chunk_platforms.append(rect)
                break
    # If no platforms detected, create a default ground for the chunk
    if not chunk_platforms:
        chunk_platforms.append(pygame.Rect(0, SCREEN_HEIGHT - 120, SCREEN_WIDTH, 120))

    # Repeat platforms for each chunk, and extend their left/right edges for offscreen enemy spawning
    PLATFORM_BUFFER = 800  # pixels to extend each side
    platforms = []
    for i in range(NUM_CHUNKS):
        x_offset = i * WORLD_CHUNK_WIDTH
        for plat in chunk_platforms:
            plat_copy = plat.copy()
            plat_copy.x += x_offset
            # Extend left and right
            plat_copy.x -= PLATFORM_BUFFER
            plat_copy.width += PLATFORM_BUFFER * 2
            platforms.append(plat_copy)

    GROUND_Y = max((p.top for p in platforms), default=SCREEN_HEIGHT)

    # --- Scenery for parallax (clouds and bushes) ---
    # Clouds: white rectangles near top, repeat across world
    clouds = []
    cloud_spacing = 220
    for i in range(NUM_CHUNKS * 2):
        cx = i * cloud_spacing + random.randint(-50, 50)
        cy = random.randint(30, 110)
        cw = random.randint(80, 160)
        ch = random.randint(30, 60)
        clouds.append({'x': cx, 'y': cy, 'w': cw, 'h': ch})

    # Bushes: green squares scattered across brown platforms and a bit above
    bushes = []
    bush_count = NUM_CHUNKS * 18  # much more bushes
    for _ in range(bush_count):
        # Pick a random platform
        plat = random.choice(platforms)
        # Place bush somewhere along the platform, possibly a bit above
        bx = random.randint(plat.left, plat.right)
        # y can be anywhere from a little above the platform to a little below
        y_top = plat.top - random.randint(0, 30)  # up to 30px above platform
        y_bot = plat.top + random.randint(0, plat.height // 2)
        by = random.randint(y_top, y_bot)
        bs = random.randint(18, 38)
        bushes.append({'x': bx, 'y': by, 's': bs})

    # Split bushes: 2/3 behind, 1/3 in front
    random.shuffle(bushes)
    split_idx = int(len(bushes) * 2 / 3)
    bushes_behind = bushes[:split_idx]
    bushes_front = bushes[split_idx:]

    # helper: find platform top under x
    def find_platform_top_for_x(x_center):
        candidates = [plat for plat in platforms if plat.left <= x_center <= plat.right]
        if candidates:
            return max(plat.top for plat in candidates)
        return GROUND_Y

    # --- Entities ---
    class Player(pygame.sprite.Sprite):
        def try_jump(self):
            # Allow jump if on ground or within coyote time
            if self.on_ground or self.coyote_timer > 0:
                self.vel.y = PLAYER_JUMP_V
                self.on_ground = False
                self.coyote_timer = 0
        def __init__(self, x, y):
            super().__init__()
            self.facing_left = False
            self.image = player_img_orig
            self.base_image = player_img_orig
            # Shrink collision rect to 75% of image size, centered
            full_rect = self.image.get_rect(midbottom=(x, y))
            shrink = 0.75
            w, h = full_rect.width, full_rect.height
            new_w = int(w * shrink)
            new_h = int(h * shrink * 1.1)  # 10% taller
            dx = (w - new_w) // 2
            dy = (h - new_h) // 2
            self.rect = pygame.Rect(full_rect.left + dx, full_rect.top + dy, new_w, new_h)
            # Now safe to use self.rect for duck/crouch images
            self.normal_img = self.image.copy()
            self.duck_img = pygame.transform.scale(self.normal_img, (self.rect.width, self.rect.height // 2))
            # Shrink collision rect to 75% of image size, centered
            full_rect = self.image.get_rect(midbottom=(x, y))
            shrink = 0.75
            w, h = full_rect.width, full_rect.height
            new_w = int(w * shrink)
            new_h = int(h * shrink * 1.1)  # 10% taller
            dx = (w - new_w) // 2
            dy = (h - new_h) // 2
            self.rect = pygame.Rect(full_rect.left + dx, full_rect.top + dy, new_w, new_h)
            self.pos = pygame.math.Vector2(self.rect.topleft)
            self.vel = pygame.math.Vector2(0, 0)
            self.acc = pygame.math.Vector2(0, 0)
            self.on_ground = False
            self.coyote_timer = 0.0
            self.jump_buffer_timer = 0.0
            self.riding_enemy = None  # Track if riding an enemy

            # --- Player dash/crouch state ---
            self.is_dashing = False
            self.dash_dir = 0
            self.dash_timer = 0
            self.is_crouching = False
            self.is_ducking = False
            self.DASH_SPEED = 16

            # --- Player death/animation state ---
            self.dead = False
            self.death_angle = 0
            self.death_angular_speed = random.uniform(6, 12) * random.choice([-1, 1])

        def update(self, dt):
            if self.dead:
                # Dramatic death: fall, rotate, ignore platforms
                self.vel.y += GRAVITY * dt * 60
                self.pos.y += self.vel.y * dt * 60
                self.death_angle += self.death_angular_speed
                self.image = pygame.transform.rotate(self.base_image, self.death_angle)
                self.rect = self.image.get_rect(center=self.rect.center)
                return

            keys = pygame.key.get_pressed()
            self.acc.x = 0
            moving_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
            moving_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
            if moving_left:
                self.acc.x = -PLAYER_ACC
            if moving_right:
                self.acc.x = PLAYER_ACC

            # apply friction
            self.acc.x += self.vel.x * PLAYER_FRICTION

            # integrate
            self.vel.x += self.acc.x * dt * 60
            # clamp
            if abs(self.vel.x) > PLAYER_MAX_SPEED:
                self.vel.x = PLAYER_MAX_SPEED * (1 if self.vel.x > 0 else -1)

            # gravity
            self.vel.y += GRAVITY * dt * 60

            # If riding an enemy, stick to its x position
            if self.riding_enemy and self.on_ground:
                # Follow enemy's x movement
                self.pos.x = self.riding_enemy.rect.centerx - self.rect.width // 2
            else:
                self.pos.x += self.vel.x * dt * 60
            self.pos.y += self.vel.y * dt * 60
            self.rect.topleft = (round(self.pos.x), round(self.pos.y))

            # Prevent player leaving world bounds (not just screen)
            if self.pos.x < 0:
                self.pos.x = 0
                self.vel.x = 0
            max_x = WORLD_WIDTH - self.rect.width
            if self.pos.x > max_x:
                self.pos.x = max_x
                self.vel.x = 0
            self.rect.topleft = (round(self.pos.x), round(self.pos.y))

            # collisions with platforms
            self.on_ground = False
            prev_bottom = self.rect.bottom
            for plat in platforms:
                if self.rect.colliderect(plat):
                    # only resolve if coming from above
                    if prev_bottom <= plat.top + 8:
                        self.rect.bottom = plat.top
                        self.pos.y = self.rect.y
                        self.vel.y = 0
                        self.on_ground = True

            # fallback ground
            if not self.on_ground and self.rect.bottom >= GROUND_Y:
                self.rect.bottom = GROUND_Y
                self.pos.y = self.rect.y
                self.vel.y = 0
                self.on_ground = True

            # timers
            if self.on_ground:
                self.coyote_timer = COYOTE_TIME
            else:
                self.coyote_timer = max(0.0, self.coyote_timer - dt)
            self.jump_buffer_timer = max(0.0, self.jump_buffer_timer - dt)

            # Dash logic
            if self.is_dashing:
                if self.dash_timer > 0:
                    self.vel.x = self.DASH_SPEED * self.dash_dir
                    self.dash_timer -= dt
                else:
                    self.is_dashing = False

            # Flip image based on direction
            if self.vel.x < -0.1:
                if not self.facing_left:
                    self.facing_left = True
                    self.image = pygame.transform.flip(self.base_image, True, False)
            elif self.vel.x > 0.1:
                if self.facing_left:
                    self.facing_left = False
                    self.image = self.base_image

    class Enemy(pygame.sprite.Sprite):
        def __init__(self, x, y):
            super().__init__()
            self.on_ground = False
            self.facing_right = False
            self.base_image = enemy_img_orig
            self.image = self.base_image
            # Shrink collision rect to 75% of image size, centered
            full_rect = self.image.get_rect(midbottom=(x, y))
            shrink = 0.75
            w, h = full_rect.width, full_rect.height
            new_w = int(w * shrink)
            new_h = int(h * shrink * 1.1)  # 10% taller
            dx = (w - new_w) // 2
            dy = (h - new_h) // 2
            self.rect = pygame.Rect(full_rect.left + dx, full_rect.top + dy, new_w, new_h)
            # Randomize speed and direction
            speed = random.uniform(1.2, 2.8)
            direction = random.choice([-1, 1])
            self.vel = pygame.math.Vector2(speed * direction, 0)
            self.patrol_bounds = None
            self.rider_count = 0  # How many times player has landed on head
            self.dead = False
            self.death_angle = 0
            self.death_angular_speed = random.uniform(6, 12) * random.choice([-1, 1])
            self.jump_cooldown = random.uniform(1.0, 2.5)
            self.jump_timer = 0

        def update(self, dt):
            if self.dead:
                # Dramatic death: fall, rotate, ignore platforms
                self.vel.y += GRAVITY * dt * 60
                self.rect.y += int(self.vel.y * dt * 60)
                self.death_angle += self.death_angular_speed
                # Rotate image for dramatic effect
                self.image = pygame.transform.rotate(self.base_image, self.death_angle)
                # Remove if off screen
                if self.rect.top > SCREEN_HEIGHT + 400 or self.rect.left < -400 or self.rect.right > WORLD_WIDTH + 400:
                    self.kill()
                return

            # gravity
            self.vel.y += GRAVITY * dt * 60
            self.rect.y += int(self.vel.y * dt * 60)

            prev_bottom = self.rect.bottom
            for plat in platforms:
                if self.rect.colliderect(plat):
                    if prev_bottom <= plat.top + 8:
                        self.rect.bottom = plat.top
                        self.vel.y = 0

            # patrol horizontally if bounds set
            if self.patrol_bounds:
                self.rect.x += int(self.vel.x * dt * 60)
                if self.rect.left < self.patrol_bounds[0] or self.rect.right > self.patrol_bounds[1]:
                    self.vel.x *= -1
            else:
                self.rect.x += int(self.vel.x * dt * 60)

            # Jump logic: jump periodically
            self.jump_timer += dt
            if self.jump_timer > self.jump_cooldown and self.on_ground:
                self.vel.y = -12  # enemy jump velocity
                self.jump_timer = 0
                self.jump_cooldown = random.uniform(1.0, 2.5)

            # Flip image based on direction (face right when moving right)
            if self.vel.x > 0.1:
                if not self.facing_right:
                    self.facing_right = True
                    self.image = pygame.transform.flip(self.base_image, True, False)
            elif self.vel.x < -0.1:
                if self.facing_right:
                    self.facing_right = False
                    self.image = self.base_image

    # Create groups and spawn
    all_sprites = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    # spawn player on leftmost platform in world
    left_x = 40
    player_y = find_platform_top_for_x(left_x) if 'find_platform_top_for_x' in globals() else GROUND_Y
    player = Player(left_x, player_y)
    player.health = 10
    player.damage_cooldown = 0
    all_sprites.add(player)

    # spawn enemies on rightmost platforms in world
    for i in range(2):
        right_x = WORLD_WIDTH - 60 - i * 80
        py = find_platform_top_for_x(right_x) if 'find_platform_top_for_x' in globals() else GROUND_Y
        e = Enemy(right_x, py)
        # set simple patrol bounds on that platform
        for plat in platforms:
            if plat.left <= right_x <= plat.right:
                e.patrol_bounds = (plat.left + 10, plat.right - 10)
                break
        enemies.add(e)
        all_sprites.add(e)

    # Increase number of enemies
    NUM_ENEMIES = 15  # or any large number you want
    for _ in range(NUM_ENEMIES):
        plat = random.choice(platforms)
        ex = random.randint(plat.left + 20, plat.right - 20)
        ey = plat.top
        e = Enemy(ex, ey)
        e.rect.bottom = plat.top
        e.patrol_bounds = (plat.left + 10, plat.right - 10)
        enemies.add(e)
        all_sprites.add(e)

    # respawn helper
    ENEMY_RESPAWN_MS = 1500
    last_spawn = pygame.time.get_ticks()

    # --- Main loop ---
    running = True
    death_time = None
    while running:
        dt = clock.tick(FPS) / 1000.0

        dash_this_frame = False
        crouch_this_frame = False
        keys = pygame.key.get_pressed()
        alt_held = keys[pygame.K_LALT] or keys[pygame.K_RALT]
        left_held = keys[pygame.K_LEFT]
        right_held = keys[pygame.K_RIGHT]
        moving = abs(player.vel.x) > 0.1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    player.try_jump()
                elif (event.key == pygame.K_LALT or event.key == pygame.K_RALT):
                    # Dash if L/R held, else duck
                    if left_held or right_held:
                        player.is_dashing = True
                        player.dash_dir = -1 if left_held else 1
                        player.dash_timer = DASH_TIME
                    else:
                        if not player.is_ducking:
                            player.is_ducking = True
                            bottom = player.rect.bottom
                            player.image = pygame.transform.scale(player.normal_img, (player.rect.width, player.rect.height // 2))
                            player.rect.height = player.image.get_height()
                            player.rect.bottom = bottom
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_SPACE:
                    if player.vel.y < 0:
                        player.vel.y *= 0.5
                elif (event.key == pygame.K_LALT or event.key == pygame.K_RALT):
                    player.is_dashing = False
                    if player.is_ducking:
                        player.is_ducking = False
                        bottom = player.rect.bottom
                        player.image = player.normal_img
                        player.rect.height = player.normal_img.get_height()
                        player.rect.bottom = bottom

        # update
        all_sprites.update(dt)

        # respawn enemies if too few (keep at least 2 near player, distributed near player)
        visible_enemy_count = 0
        for e in enemies:
            if (e.rect.right >= cam_x - 200 and e.rect.left <= cam_x + SCREEN_WIDTH + 200):
                visible_enemy_count += 1
        # Increase minimum visible enemies to 5
        min_visible_enemies = 5
        if visible_enemy_count < min_visible_enemies and pygame.time.get_ticks() - last_spawn > ENEMY_RESPAWN_MS:
            # Spawn new enemy on a platform outside the visible play area, at a similar y to the player
            px = int(player.pos.x)
            py = int(player.pos.y)
            # Only platforms fully outside the visible area and near player's y
            candidate_platforms = [plat for plat in platforms if (plat.right < cam_x - 100 or plat.left > cam_x + SCREEN_WIDTH + 100) and abs(plat.top - py) < 60]
            # If no such platform, relax y constraint
            if not candidate_platforms:
                candidate_platforms = [plat for plat in platforms if (plat.right < cam_x - 100 or plat.left > cam_x + SCREEN_WIDTH + 100)]
            # If still none, allow any platform
            if not candidate_platforms:
                candidate_platforms = platforms
            plat = random.choice(candidate_platforms)
            spawn_x = random.randint(plat.left + 20, plat.right - 20)
            ne = Enemy(spawn_x, plat.top)
            ne.rect.bottom = plat.top
            ne.patrol_bounds = (plat.left + 10, plat.right - 10)
            enemies.add(ne)
            all_sprites.add(ne)
            last_spawn = pygame.time.get_ticks()

        # collisions: player <-> enemies
        hits = pygame.sprite.spritecollide(player, enemies, False)
        player.riding_enemy = None
        for h in hits:
            # Check if player is landing on top of enemy (like a platform)
            player_bottom = player.rect.bottom
            enemy_top = h.rect.top
            prev_player_bottom = player.rect.bottom - player.vel.y * dt * 60
            # If coming from above and feet are just above enemy's head
            if player.vel.y > 0 and prev_player_bottom <= enemy_top + 8 and player_bottom >= enemy_top and not h.dead:
                # Land on enemy's head: treat as platform
                player.rect.bottom = enemy_top
                player.pos.y = player.rect.y
                player.vel.y = 0
                player.on_ground = True
                player.riding_enemy = h
                # Increment ride count, kill after 2 jumps
                if not hasattr(h, 'rider_count'):
                    h.rider_count = 0
                h.rider_count += 1
                if h.rider_count >= 2:
                    h.dead = True
                    h.vel.y = -12  # dramatic bounce
            elif not h.dead:
                # Not landing on head: take damage and push player away (side collision)
                if not hasattr(player, 'damage_cooldown') or player.damage_cooldown <= 0:
                    if not hasattr(player, 'health'):
                        player.health = 5
                    player.health -= 1
                    player.damage_cooldown = 1.0  # 1 second invuln
                    # Visual: flash player black->red for 6 frames
                if h.rect.centerx > player.rect.centerx:
                    player.pos.x -= 20
                else:
                    player.pos.x += 20
                player.rect.topleft = (round(player.pos.x), round(player.pos.y))
            # Enemy jumps on player
            if h.vel.y > 0 and h.rect.bottom <= player.rect.top + 8 and h.rect.bottom >= player.rect.top:
                # Enemy is coming down and lands on player
                player.health -= 1
                # Optional: add knockback or visual feedback
        # Damage cooldown timer
        if hasattr(player, 'damage_cooldown') and player.damage_cooldown > 0:
            player.damage_cooldown -= dt
        # Damage flash timer
        if hasattr(player, 'damage_flash_frames') and player.damage_flash_frames > 0:
            # Replace all black pixels in player image with red
            arr = pygame.surfarray.pixels3d(player.image)
            mask = (arr[:,:,0] == 0) & (arr[:,:,1] == 0) & (arr[:,:,2] == 0)
            arr[mask] = (255,0,0)
            del arr
            player.damage_flash_frames -= 1
            if player.damage_flash_frames == 0:
                # Restore black pixels
                arr = pygame.surfarray.pixels3d(player.image)
                mask = (arr[:,:,0] == 255) & (arr[:,:,1] == 0) & (arr[:,:,2] == 0)
                arr[mask] = (0,0,0)
                del arr
        # Damage cooldown timer
        if hasattr(player, 'damage_cooldown') and player.damage_cooldown > 0:
            player.damage_cooldown -= dt

        # --- Camera logic: center on player ---
        cam_x = int(player.pos.x + player.rect.width // 2 - SCREEN_WIDTH // 2)
        cam_x = max(0, min(cam_x, WORLD_WIDTH - SCREEN_WIDTH))

        # draw background, repeat horizontally
        if bg_img:
            for i in range((SCREEN_WIDTH // bg_width) + 3):
                bx = i * bg_width - (cam_x % bg_width)
                world_bx = cam_x - (cam_x % bg_width) + i * bg_width
                if 0 <= world_bx < WORLD_WIDTH:
                    screen.blit(bg_img, (bx, 0))
        else:
            screen.fill(WHITE)

        # Parallax scenery: clouds (slower)
        cloud_offset = cam_x * 0.3
        for c in clouds:
            dx = c['x'] - cloud_offset
            # Draw clouds if any part is visible on screen
            if dx + c['w'] > 0 and dx < SCREEN_WIDTH:
                pygame.draw.ellipse(screen, WHITE, (dx, c['y'], c['w'], c['h']))

        # Platforms (brown)
        for plat in platforms:
            if plat.right >= cam_x and plat.left <= cam_x + SCREEN_WIDTH:
                pygame.draw.rect(screen, BROWN, (plat.left - cam_x, plat.top, plat.width, plat.height))

        # Bushes (behind sprites)
        bush_offset = cam_x * 0.6
        for b in bushes_behind:
            dx = b['x'] - bush_offset
            if dx + b['s'] > 0 and dx < SCREEN_WIDTH:
                pygame.draw.rect(screen, (34, 139, 34), (dx, b['y'], b['s'], b['s']))

        # Draw sprites at camera-relative positions
        for sprite in all_sprites:
            draw_x = sprite.rect.x - cam_x
            draw_y = sprite.rect.y
            screen.blit(sprite.image, (draw_x, draw_y))
            if 0 <= draw_x < SCREEN_WIDTH and 0 <= draw_y < SCREEN_HEIGHT:
                screen.blit(sprite.image, (draw_x, draw_y))

        # Bushes (in front of sprites)
        for b in bushes_front:
            dx = b['x'] - bush_offset
            if dx + b['s'] > 0 and dx < SCREEN_WIDTH:
                pygame.draw.rect(screen, (34, 139, 34), (dx, b['y'], b['s'], b['s']))

        # Draw player health
        font = pygame.font.SysFont(None, 36)
        health_text = font.render(f"Health: {max(player.health, 0)}", True, (255,0,0) if player.health <= 3 else (0,0,0))
        screen.blit(health_text, (20, 20))

        # Check for player death
        if hasattr(player, 'health') and player.health <= 0 and not player.dead:
            player.dead = True
            player.vel.y = -10  # dramatic bounce
            player.death_angle = 0
            player.death_angular_speed = random.uniform(6, 12) * random.choice([-1, 1])
            death_time = pygame.time.get_ticks()
            # Freeze all enemies
            for e in enemies:
                e.dead = True

        # If player is dead and off screen, show GAME OVER and freeze frame
        if death_time is not None and pygame.time.get_ticks() - death_time > 1500:
            # Draw GAME OVER overlay
            font = pygame.font.SysFont(None, 120)
            go_text = font.render("GAME OVER", True, (255,0,0))
            text_rect = go_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 80))
            screen.blit(go_text, text_rect)
            # Draw buttons
            btn_font = pygame.font.SysFont(None, 60)
            restart_text = btn_font.render("Restart", True, (255,255,255), (0,128,0))
            quit_text = btn_font.render("Quit", True, (255,255,255), (128,0,0))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 40))
            quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 120))
            screen.blit(restart_text, restart_rect)
            screen.blit(quit_text, quit_rect)
            pygame.display.flip()
            # Wait for button click or quit
            while True:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        mx, my = event.pos
                        if restart_rect.collidepoint(mx, my):
                            main()  # restart game
                            return
                        elif quit_rect.collidepoint(mx, my):
                            pygame.quit()
                            sys.exit()
                pygame.time.wait(50)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
