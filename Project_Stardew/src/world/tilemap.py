import pygame
from src.settings import *
from src.world.tile_data import TileData

class TileMap:
    def __init__(self, filename):
        # Load raw character data first
        raw_data = []
        try:
            with open(filename, 'rt') as f:
                for line in f:
                    raw_data.append(list(line.strip()))
        except FileNotFoundError:
            print(f"ERROR: Could not find map file at {filename}")
            # Create a tiny fallback map to prevent crash
            raw_data = ["..........", ".........."]

        # Calculate dimensions
        self.tile_width = len(raw_data[0]) if raw_data else 0
        self.tile_height = len(raw_data)
        self.width = self.tile_width * TILESIZE
        self.height = self.tile_height * TILESIZE
        
        # Convert to TileData objects
        self.tile_data = []
        for row, tiles in enumerate(raw_data):
            tile_row = []
            for col, tile_char in enumerate(tiles):
                tile_data = TileData(tile_char, col, row)
                tile_row.append(tile_data)
            self.tile_data.append(tile_row)
        
        # Keep raw data for backward compatibility
        self.data = raw_data
        
        # Define collision tiles (Walls and Water)
        self.walls = [] 
        for row, tiles in enumerate(raw_data):
            for col, tile in enumerate(tiles):
                # Add '#' (Walls) and '~' (Water) to collision list
                if tile == '#' or tile == '~': 
                    self.walls.append(pygame.Rect(col * TILESIZE, row * TILESIZE, TILESIZE, TILESIZE))
        
        # Alias for compatibility with code that uses map_data
        self.map_data = self.data
    
    def get_tile_data(self, x, y):
        """Get TileData object at grid coordinates."""
        if 0 <= y < len(self.tile_data) and 0 <= x < len(self.tile_data[0]):
            return self.tile_data[y][x]
        return None

    def is_solid(self, px, py):
        """
        Check if a pixel coordinate is solid (wall or water).
        Returns True if the tile at this position is solid.
        """
        # Convert pixel coordinates to grid coordinates
        gx = int(px // TILESIZE)
        gy = int(py // TILESIZE)
        
        # Check bounds
        if gy < 0 or gy >= len(self.tile_data) or gx < 0 or gx >= len(self.tile_data[0]):
            return True  # Out of bounds is considered solid
        
        # Check if tile is solid using TileData
        tile_data = self.tile_data[gy][gx]
        tile_char = tile_data.get_char()
        return tile_char == '#' or tile_char == '~'

    def change_tile(self, x, y, new_char):
        """
        Change a tile's character. Updates both TileData and raw data.
        """
        if 0 <= y < len(self.tile_data) and 0 <= x < len(self.tile_data[0]):
            # Update TileData
            tile_data = self.tile_data[y][x]
            tile_data.set_char(new_char)
            
            # Update raw data for backward compatibility
            self.data[y][x] = new_char
            self.map_data[y][x] = new_char
    
    def till_tile(self, x, y):
        """
        Till a tile (convert grass to tilled soil).
        Returns True if successful.
        """
        tile_data = self.get_tile_data(x, y)
        if not tile_data:
            return False
        
        tile_char = tile_data.get_char()
        # Can only till grass tiles
        if tile_char == 'G' or tile_char == '.':
            self.change_tile(x, y, 'H')
            return True
        return False

    def render(self, surface, camera_offset=(0, 0)):
        """
        Render the tilemap with optional camera offset.
        
        Args:
            surface: Pygame surface to draw on
            camera_offset: (offset_x, offset_y) tuple for camera positioning
        """
        offset_x, offset_y = camera_offset
        
        for row, tile_row in enumerate(self.tile_data):
            for col, tile_data in enumerate(tile_row):
                x = col * TILESIZE + offset_x
                y = row * TILESIZE + offset_y
                
                # Skip tiles outside viewport (optimization)
                if x + TILESIZE < 0 or x > surface.get_width():
                    continue
                if y + TILESIZE < 0 or y > surface.get_height():
                    continue
                
                tile_char = tile_data.get_char()
                
                # Default Color
                color = GREEN 
                
                # Logic to determine color based on text symbol
                if tile_char == '#':
                    color = WALL_COLOR
                elif tile_char == '~':
                    color = WATER_COLOR
                elif tile_char == '=':
                    color = WOOD_COLOR
                elif tile_char == 'D':
                    color = DIRT_COLOR
                elif tile_char == '.':
                    color = GREEN
                elif tile_char == 'G': # Alternate grass decoration
                    color = (30, 120, 30)
                elif tile_char == 'H': # Tilled soil
                    # Show darker if watered
                    if tile_data.is_watered:
                        color = (80, 50, 20)  # Darker brown when watered
                    else:
                        color = SOIL_COLOR
                
                # Draw the tile
                pygame.draw.rect(surface, color, (x, y, TILESIZE, TILESIZE))
                
                # Optional: Subtle grid lines for better visibility
                # pygame.draw.rect(surface, (50, 50, 50), (x, y, TILESIZE, TILESIZE), 1)

    def make_map(self):
        # Create a Surface to draw the map onto
        temp_surface = pygame.Surface((self.width, self.height))
        self.render(temp_surface)
        return temp_surface