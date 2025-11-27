import pygame
from src.settings import *
from src.systems.inventory import Inventory

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, map_ref):
        super().__init__()
        self.map = map_ref 
        
        # Visuals
        self.image = pygame.Surface((TILESIZE, TILESIZE))
        self.image.fill((200, 50, 50)) 
        self.rect = self.image.get_rect()
        
        # Position
        self.x = float(x * TILESIZE)
        self.y = float(y * TILESIZE)
        self.rect.topleft = (int(self.x), int(self.y))
        
        # Stats
        self.speed = 200
        
        # Direction tracking for facing
        self.last_dx = 0  # Last horizontal movement direction (-1, 0, or 1)
        self.last_dy = 0  # Last vertical movement direction (-1, 0, or 1)
        
        # Inventory & Selection
        self.inventory = Inventory()
        self.selected_index = 0 # <--- NEW: Which slot is active?
        
        # Starter Kit - use item IDs from ItemDatabase
        self.inventory.add_item("turnip_seed", 5)
        # Give player a hoe to start with
        from src.core.item_loader import ItemDatabase
        item_db = ItemDatabase()
        if item_db.is_valid("hoe"):
            self.inventory.add_item("hoe", 1)

    def update(self, dt):
        self.input(dt)
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def input(self, dt):
        keys = pygame.key.get_pressed()
        
        # Movement
        dx = 0
        dy = 0
        if keys[pygame.K_w]: dy = -1
        if keys[pygame.K_s]: dy = 1
        if keys[pygame.K_a]: dx = -1
        if keys[pygame.K_d]: dx = 1

        # Track direction (before normalization for diagonal)
        if dx != 0:
            self.last_dx = dx
        if dy != 0:
            self.last_dy = dy

        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        self.move(dx * self.speed * dt, 0)
        self.move(0, dy * self.speed * dt)
        
        # Inventory Selection (Keys 1-9)
        # We verify if the key was just pressed in the Event Loop, 
        # but for simple polling:
        if keys[pygame.K_1]: self.selected_index = 0
        if keys[pygame.K_2]: self.selected_index = 1
        if keys[pygame.K_3]: self.selected_index = 2
        if keys[pygame.K_4]: self.selected_index = 3
        if keys[pygame.K_5]: self.selected_index = 4

    def get_active_item(self):
        """Returns the item ID of the currently selected item, or None"""
        # Convert dict keys to a list: ["turnip", "turnip_seed"]
        item_list = list(self.inventory.items.keys())
        
        if self.selected_index < len(item_list):
            return item_list[self.selected_index]
        return None
    
    def get_facing_tile(self):
        """
        Returns the tile coordinate (gx, gy) that the player is facing
        based on their last movement direction.
        
        Returns:
            tuple: (gx, gy) tile coordinates, or None if no direction set
        """
        # Get player's current tile position
        player_gx = int(self.x // TILESIZE)
        player_gy = int(self.y // TILESIZE)
        
        # If no direction has been set, default to down (south)
        if self.last_dx == 0 and self.last_dy == 0:
            self.last_dy = 1  # Default to facing down
        
        # Calculate facing tile
        facing_gx = player_gx + self.last_dx
        facing_gy = player_gy + self.last_dy
        
        return (facing_gx, facing_gy)

    def move(self, dx, dy):
        if dx != 0:
            self.x += dx
            self.rect.x = int(self.x)
            if self.check_collision():
                self.x -= dx
                self.rect.x = int(self.x)
        if dy != 0:
            self.y += dy
            self.rect.y = int(self.y)
            if self.check_collision():
                self.y -= dy
                self.rect.y = int(self.y)

    def check_collision(self):
        hit_box = self.rect.inflate(-10, -10)
        points = [hit_box.topleft, hit_box.topright, hit_box.bottomleft, hit_box.bottomright]
        for p in points:
            if self.map.is_solid(p[0], p[1]):
                return True
        return False
        
    def draw(self, surface, camera_offset=(0, 0)):
        """
        Draw the player with camera offset.
        
        Args:
            surface: Pygame surface to draw on
            camera_offset: (offset_x, offset_y) tuple for camera positioning
        """
        offset_x, offset_y = camera_offset
        draw_rect = self.rect.move(offset_x, offset_y)
        surface.blit(self.image, draw_rect)