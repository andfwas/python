import pygame

# Initialize Pygame
pygame.init()

# Set display dimensions
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("My Platformer Game")

# Colors
BLUE = (0, 0, 255)

# Player settings
player_x = WIDTH // 2  # Start in the center
player_y = HEIGHT // 2
player_size = 50
player_speed = 0.2

# Game loop
running = True
while running:
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Handle player movement 
    keys = pygame.key.get_pressed()
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        player_x -= player_speed
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        player_x += player_speed
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        player_y -= player_speed
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        player_y += player_speed

    # Collision detection (keep player within the screen)
    if player_x < 0:
        player_x = 0
    elif player_x + player_size > WIDTH:
        player_x = WIDTH - player_size
    if player_y < 0:
        player_y = 0
    elif player_y + player_size > HEIGHT:
        player_y = HEIGHT - player_size

    # Clear the screen (fill with blue)
    screen.fill(BLUE)

    # Draw the player (a square) 
    pygame.draw.rect(screen, (255, 255, 255), (player_x, player_y, player_size, player_size))

    # Update the display
    pygame.display.flip()

# Quit Pygame
pygame.quit()
