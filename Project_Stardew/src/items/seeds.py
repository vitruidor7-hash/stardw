from src.items.tool import Tool

class Seeds(Tool):
    """
    Seeds that can be planted on tilled soil.
    """
    
    def __init__(self, item_id, item_db):
        super().__init__(item_id, item_db)
        # Get the crop type this seed produces
        self.crop_type_id = item_db.get_plant_result(item_id)
    
    def can_use_on(self, game, tile_x, tile_y):
        """Seeds can only be planted on tilled soil (H) that doesn't already have a crop"""
        if not super().can_use_on(game, tile_x, tile_y):
            return False
        
        # Check if tile is tilled soil
        tile_type = game.map.map_data[tile_y][tile_x]
        if tile_type != 'H':
            return False
        
        # Check if there's already a crop here
        if (tile_x, tile_y) in game.crop_manager.crops:
            return False
        
        # Check if this seed has a valid crop result
        if not self.crop_type_id:
            return False
        
        return True
    
    def on_use(self, game, tile_x, tile_y):
        """
        Plant the seed on tilled soil.
        """
        if not self.can_use_on(game, tile_x, tile_y):
            return False
        
        # Plant the crop
        if game.crop_manager.plant_crop(tile_x, tile_y, self.crop_type_id):
            # Remove seed from inventory
            game.player.inventory.remove_item(self.item_id)
            crop_name = game.item_db.get_name(self.crop_type_id)
            print(f"[Seeds] Planted {crop_name} at ({tile_x}, {tile_y})")
            return True
        
        return False

