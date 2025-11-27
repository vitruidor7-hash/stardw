import pygame
from src.settings import *

class Cursor:
    def __init__(self):
        # FIX: Changed TILE_SIZE to TILESIZE to match settings.py
        self.image = pygame.Surface((TILESIZE, TILESIZE))
        self.image.fill(HIGHLIGHT_COLOR)
        self.image.set_alpha(100) # Transparent
        self.rect = self.image.get_rect()
        self.grid_x = 0
        self.grid_y = 0

    def update(self, camera=None):
        """
        Update cursor position based on mouse.
        
        Args:
            camera: Optional Camera instance to convert screen to world coordinates
        """
        # Get mouse position (screen coordinates)
        mx, my = pygame.mouse.get_pos()
        
        # Convert to world coordinates if camera provided
        if camera:
            world_x, world_y = camera.screen_to_world(mx, my)
            # Calculate grid coordinates from world position
            self.grid_x = int(world_x // TILESIZE)
            self.grid_y = int(world_y // TILESIZE)
            # Update rect in world coordinates
            self.rect.x = self.grid_x * TILESIZE
            self.rect.y = self.grid_y * TILESIZE
        else:
            # Fallback: use screen coordinates directly
            self.grid_x = mx // TILESIZE
            self.grid_y = my // TILESIZE
            self.rect.x = self.grid_x * TILESIZE
            self.rect.y = self.grid_y * TILESIZE

    def get_hovered_tile(self):
        """Returns the grid coordinates (gx, gy) of the tile under the cursor"""
        return (self.grid_x, self.grid_y)

    def draw(self, surface, camera_offset=(0, 0)):
        """
        Draw the cursor with camera offset.
        Cursor follows mouse in screen space but needs world-to-screen conversion.
        
        Args:
            surface: Pygame surface to draw on
            camera_offset: (offset_x, offset_y) tuple for camera positioning
        """
        offset_x, offset_y = camera_offset
        draw_rect = self.rect.move(offset_x, offset_y)
        surface.blit(self.image, draw_rect)