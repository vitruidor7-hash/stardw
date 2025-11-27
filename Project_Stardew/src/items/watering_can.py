from src.items.tool import Tool

class WateringCan(Tool):
    """
    Tool for watering crops and tilled soil. Some crops require water to grow.
    """
    
    def can_use_on(self, game, tile_x, tile_y):
        """Watering can can be used on tilled soil or crops that require water"""
        if not super().can_use_on(game, tile_x, tile_y):
            return False
        
        tile_data = game.map.get_tile_data(tile_x, tile_y)
        if not tile_data:
            return False
        
        # Can water tilled soil
        if tile_data.is_tilled:
            return True
        
        # Can water crops that require water
        if (tile_x, tile_y) in game.crop_manager.crops:
            crop = game.crop_manager.crops[(tile_x, tile_y)]
            return crop.get("requires_water", False)
        
        return False
    
    def on_use(self, game, tile_x, tile_y):
        """
        Water the tile (and crop if present).
        Updates both TileData and crop data.
        """
        if not self.can_use_on(game, tile_x, tile_y):
            return False
        
        tile_data = game.map.get_tile_data(tile_x, tile_y)
        if not tile_data:
            return False
        
        # Water the tile
        from src.core.game import Game
        current_day = game.time_manager.day if hasattr(game, 'time_manager') else None
        tile_data.water(current_day)
        
        # Also update crop if present
        if (tile_x, tile_y) in game.crop_manager.crops:
            crop = game.crop_manager.crops[(tile_x, tile_y)]
            if crop.get("requires_water", False):
                crop["watered"] = True
                crop_name = game.item_db.get_name(crop["type"])
                print(f"[WateringCan] Watered {crop_name} at ({tile_x}, {tile_y})")
            else:
                print(f"[WateringCan] Watered soil at ({tile_x}, {tile_y})")
        else:
            print(f"[WateringCan] Watered soil at ({tile_x}, {tile_y})")
        
        return True

