import pygame

# Initialize Pygame
pygame.init()
clock = pygame.time.Clock()

# Set display dimensions
WIDTH = 1600
HEIGHT = 900
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("My Platformer Game")

# Colors
BLUE = (0, 0, 255)
GREEN = (0, 128, 0)

# Player settings
player_x = 150 
player_y = HEIGHT - 100 - 50  # Position on top of the floor
player_size = 50
player_speed = 0.01  # Reduced speed
player_y_velocity = 0
gravity = 1
is_jumping = False

# Floor settings
floor_height = 100

# Game loop
running = True
while running:
    # Set target frame rate (e.g., 60 FPS)
    dt = clock.tick(60) / 1000  # Get time in seconds

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not is_jumping:
                is_jumping = True
                player_y_velocity = -24  # Negative for upward jump

    # Handle player movement 
    keys = pygame.key.get_pressed()
        # Use dt for movement calculations
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        player_x -= player_speed * WIDTH # Adjust speed for larger screen
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        player_x += player_speed * WIDTH

    # Apply gravity
    player_y_velocity += gravity
    player_y += player_y_velocity

    # Check for immediate jump on landing
    if player_y + player_size >= HEIGHT - floor_height and is_jumping:
        player_y = HEIGHT - floor_height - player_size
        # Reset only x-velocity, maintain upward jump if space is held
        player_y_velocity = 0

    # Keep player within bounds & check for landing on floor
    if player_x < 0:
        player_x = 0
    elif player_x + player_size > WIDTH:
        player_x = WIDTH - player_size
    if player_y + player_size >= HEIGHT - floor_height:
        player_y = HEIGHT - floor_height - player_size
        player_y_velocity = 0
        is_jumping = False

    # Clear the screen
    screen.fill(BLUE)

    # Draw the floor
    pygame.draw.rect(screen, GREEN, (0, HEIGHT - floor_height, WIDTH, floor_height))

    # Draw the player
    pygame.draw.rect(screen, (255, 255, 255), (player_x, player_y, player_size, player_size))

    # Update the display
    pygame.display.flip()

# Quit Pygame
pygame.quit()
