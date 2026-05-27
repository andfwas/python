import sys
import pygame as pg
from scripts.utils import load_image, load_images
from scripts.entities import PhysicsEntity
from scripts.tilemap import Tilemap

WIDTH, HEIGHT = (640, 480)

class Game:
    def __init__(self):
        pg.init()

        pg.display.set_caption('ninja game')
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        self.display = pg.Surface((WIDTH/2, HEIGHT/2))

        self.clock = pg.time.Clock()

        self.movement = [False, False]

        self.assets = {
            'decor': load_images('tiles/decor'),
            'grass': load_images('tiles/grass'),
            'large_decor': load_images('tiles/large_decor'),
            'stone': load_images('tiles/stone'),
            'player': load_image('entities/player.png')
        }

        print(self.assets)

        self.player = PhysicsEntity(self, 'player', (50, 50), (8, 15))

        self.tilemap = Tilemap(tile_size=16)

    def run(self):
        while True:
            self.display.fill((14, 219, 248))

            self.player.update((self.movement[1] - self.movement[0], 0))
            self.player.render(self.display)
            
            for e in pg.event.get():
                if e.type == pg.QUIT:
                    pg.quit()
                    sys.exit()
                if e.type == pg.KEYDOWN:
                    if e.key == pg.K_LEFT:
                        self.movement[0] = True
                    if e.key == pg.K_RIGHT:
                        self.movement[1] = True
                if e.type == pg.KEYUP:
                    if e.key == pg.K_LEFT:
                        self.movement[0] = False
                    if e.key == pg.K_RIGHT:
                        self.movement[1] = False
            
            self.screen.blit(pg.transform.scale(self.display, self.screen.get_size()), (0, 0))
            pg.display.update()
            self.clock.tick(60)

Game().run()
