import pygame as pg

pg.init()

CLOCK = pg.time.Clock()
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
SCREEN = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pg.display.set_caption("Mario PyGame Jumping")

X_POSITION, Y_POSITION = 400, 660

jumping = False
velocity = 8

Y_GRAVITY = 1
JUMP_HEIGHT = 20
Y_VELOCITY = JUMP_HEIGHT

STANDING_SURFACE = pg.transform.scale(pg.image.load("mario_standing.png"), (48, 64))
STANDING_SURFACE_REVERSE = pg.transform.flip(pg.transform.scale(pg.image.load("mario_standing.png"), (48, 64)), True, False)
JUMPING_SURFACE = pg.transform.scale(pg.image.load("mario_jumping.png"), (48, 64))
BACKGROUND = pg.image.load("background.png")

mario_rect = STANDING_SURFACE.get_rect(center=(X_POSITION, Y_POSITION))

run = True

while run:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            run = False
    
    keys_pressed = pg.key.get_pressed()
    
    if keys_pressed[pg.K_SPACE]:
        jumping = True
    if keys_pressed[pg.K_LEFT]:
        pg.transform.flip(STANDING_SURFACE, True, False)
        if mario_rect.x > 0:
            X_POSITION -= velocity
    if keys_pressed[pg.K_RIGHT]:
        if mario_rect.x < SCREEN_WIDTH - mario_rect.width:
            X_POSITION += velocity

    SCREEN.blit(BACKGROUND, (0, 0))
    
    if jumping:
        Y_POSITION -= Y_VELOCITY
        Y_VELOCITY -= Y_GRAVITY
        if Y_VELOCITY < -JUMP_HEIGHT:
            jumping = False
            Y_VELOCITY = JUMP_HEIGHT
        mario_rect = JUMPING_SURFACE.get_rect(center=(X_POSITION, Y_POSITION))
        SCREEN.blit(JUMPING_SURFACE, mario_rect)
    else:
        mario_rect = STANDING_SURFACE.get_rect(center=(X_POSITION, Y_POSITION))
        SCREEN.blit(STANDING_SURFACE, mario_rect)

    pg.display.update()
    CLOCK.tick(60)

