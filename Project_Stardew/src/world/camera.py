import pygame
from src.settings import *

class Camera:
    def __init__(self, width, height):
        # The camera is a rectangle the size of the total map
        self.camera = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height

    def apply(self, entity):
        """ Returns a new Rect shifted by the camera offset. 
            Use this in the draw loop instead of entity.rect """
        return entity.rect.move(self.camera.topleft)

    def apply_rect(self, rect):
        """ Apply offset to raw Rects (useful for tiles/cursor) """
        return rect.move(self.camera.topleft)

    def update(self, target):
        """ Follow the target (Player) """
        # We want the target to be in the center of the screen
        x = -target.rect.centerx + int(SCREEN_WIDTH / 2)
        y = -target.rect.centery + int(SCREEN_HEIGHT / 2)

        # Limit scrolling to map size (Clamping)
        # Don't scroll past the left edge (x cannot be > 0)
        x = min(0, x) 
        # Don't scroll past the right edge
        x = max(-(self.width - SCREEN_WIDTH), x) 
        
        y = min(0, y)
        y = max(-(self.height - SCREEN_HEIGHT), y)

        self.camera = pygame.Rect(x, y, self.width, self.height)