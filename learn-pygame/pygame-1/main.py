import pygame

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

player = pygame.Rect((300, 250, 50, 50))

def move_player():
    key = pygame.key.get_pressed()
    if key[pygame.K_a] == True:
        if player.x > 0:
            player.move_ip(-1, 0)
    elif key[pygame.K_LEFT] == True:
        if player.x > 0:
            player.move_ip(-1, 0)
    elif key[pygame.K_d] == True:
        if player.x < SCREEN_WIDTH - player.width:
            player.move_ip(1, 0)
    elif key[pygame.K_RIGHT] == True:
        if player.x < SCREEN_WIDTH - player.width:
            player.move_ip(1, 0)
    elif key[pygame.K_s] == True:
        if player.y < SCREEN_HEIGHT - player.height:
            player.move_ip(0, 1)
    elif key[pygame.K_DOWN] == True:
        if player.y < SCREEN_HEIGHT - player.height:
            player.move_ip(0, 1)
    elif key[pygame.K_w] == True:
        if player.y > 0:
            player.move_ip(0, -1)
    elif key[pygame.K_UP] == True:
        if player.y > 0:
            player.move_ip(0, -1)

run = True
while run:

    screen.fill((0, 0, 0))

    pygame.draw.rect(screen, (255, 0, 0), player)

    move_player()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    pygame.display.update()

pygame.quit()
