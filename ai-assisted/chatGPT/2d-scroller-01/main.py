import pygame  # Provides all the functionalities for game development
import sys     # Used to exit the program

pygame.init()  # Initialize all imported pygame modules

# Set the dimensions of the window (e.g., width=800, height=600)
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Scrolling Troll")

# Load your background image from a file.
# Ensure you have a file named "background.png" in the same folder as the script.
bg = pygame.image.load("bg-01.jpg").convert()
bg_width, bg_height = bg.get_size()

# Variables for scrolling effect
bg_scroll = 0           # Current scrolling offset
scrolling_speed = 2     # How fast the background scrolls

# Create a simple player (a red square)
player = pygame.Surface((50, 50))  # Create a surface of width 50 and height 50
player.fill((255, 0, 0))            # Fill the surface with red color
player_rect = player.get_rect()     # Get the rectangle that represents the player for positioning

# Position the player at the center of the screen
player_rect.center = (400, 300)

# Set up a clock to manage frame rate
clock = pygame.time.Clock()

# Main game loop
while True:
    # --- Event Handling ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:  # Exit if user closes the window
            pygame.quit()
            sys.exit()

    # --- Update Game State ---
    # Update the background scrolling offset using modulo for seamless wrap-around.
    bg_scroll = (bg_scroll + scrolling_speed) % bg_width

    # Get keyboard input to move the player (optional demonstration)
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        player_rect.x -= 5
    if keys[pygame.K_RIGHT]:
        player_rect.x += 5
    if keys[pygame.K_UP]:
        player_rect.y -= 5
    if keys[pygame.K_DOWN]:
        player_rect.y += 5

    # --- Drawing Code ---
    # Clear the screen with a black fill
    screen.fill((0, 0, 0))

    # Draw the first copy of the background at negative scroll offset
    screen.blit(bg, (-bg_scroll, 0))
    # Draw the second copy of the background right after the first copy
    screen.blit(bg, (bg_width - bg_scroll, 0))

    # Draw the player on top
    screen.blit(player, player_rect)

    # Update the display
    pygame.display.flip()

    # Control the frame rate to 60 frames per second
    clock.tick(60)
