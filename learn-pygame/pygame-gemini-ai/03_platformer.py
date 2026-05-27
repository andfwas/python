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
# Initialize jump state to False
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
        print('event', event.type)
        print('keydown', pygame.KEYDOWN)
        if event.type == pygame.QUIT:
            running = False
        # Set jump state to True on spacebar press only when not jumping
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not is_jumping:
            is_jumping = True
            player_y_velocity = -24  # Negative for upward jump

    # Handle player movement (spacebar held for continuous jump)
    keys = pygame.key.get_pressed()
    # Use dt for movement calculations
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        player_x -= player_speed * WIDTH  # Adjust speed for larger screen
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        player_x += player_speed * WIDTH

            # print('hey')
    # Apply gravity and maintain jump velocity while jumping
    player_y_velocity += gravity
    if is_jumping:
        # print(player_y_velocity)
        player_y_velocity = max(player_y_velocity, -24)  # Limit jump height

    # Keep player within bounds & check for landing on floor
    if player_x < 0:
        player_x = 0
    elif player_x + player_size > WIDTH:
        player_x = WIDTH - player_size
    if player_y + player_size >= HEIGHT - floor_height:
        player_y = HEIGHT - floor_height - player_size
        # Reset jump state on landing only if spacebar is not held
        is_jumping = not keys[pygame.K_SPACE]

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
