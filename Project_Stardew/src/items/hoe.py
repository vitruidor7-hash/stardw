from src.items.tool import Tool

class Hoe(Tool):
    """
    Tool for tilling soil. Converts grass tiles to tilled soil.
    """
    
    def can_use_on(self, game, tile_x, tile_y):
        """Hoe can only be used on grass tiles"""
        if not super().can_use_on(game, tile_x, tile_y):
            return False
        
        tile_data = game.map.get_tile_data(tile_x, tile_y)
        if not tile_data:
            return False
        
        tile_char = tile_data.get_char()
        return tile_char == 'G' or tile_char == '.'  # Grass tiles
    
    def on_use(self, game, tile_x, tile_y):
        """
        Till the soil - convert grass to tilled soil (H).
        Updates TileData object with tilled status.
        """
        if not self.can_use_on(game, tile_x, tile_y):
            return False
        
        if game.map.till_tile(tile_x, tile_y):
            print(f"[Hoe] Tilled soil at ({tile_x}, {tile_y})")
            return True
        
        return False

