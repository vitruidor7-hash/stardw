class TileData:
    """
    Represents data for an active tile in the world.
    Tracks properties like watering status, soil quality, etc.
    """
    
    def __init__(self, tile_char, x, y):
        """
        Initialize tile data.
        
        Args:
            tile_char: The base character representing the tile type ('G', 'H', '.', etc.)
            x: Grid X coordinate
            y: Grid Y coordinate
        """
        self.tile_char = tile_char  # Base tile type
        self.x = x
        self.y = y
        
        # Tile properties
        self.is_watered = False
        self.soil_quality = 1.0  # 1.0 = normal, >1.0 = better, <1.0 = worse
        self.is_tilled = (tile_char == 'H')
        
        # Additional properties can be added here
        self.last_watered_day = None
        self.fertilizer_type = None
    
    def get_char(self):
        """Get the character representation of this tile."""
        return self.tile_char
    
    def set_char(self, new_char):
        """Update the base tile character."""
        self.tile_char = new_char
        # Update is_tilled based on character
        self.is_tilled = (new_char == 'H')
    
    def water(self, current_day=None):
        """Mark the tile as watered."""
        self.is_watered = True
        if current_day is not None:
            self.last_watered_day = current_day
    
    def dry(self):
        """Mark the tile as no longer watered."""
        self.is_watered = False
    
    def set_soil_quality(self, quality):
        """Set the soil quality (affects crop growth)."""
        self.soil_quality = max(0.1, min(2.0, quality))  # Clamp between 0.1 and 2.0
    
    def apply_fertilizer(self, fertilizer_type):
        """Apply fertilizer to the tile."""
        self.fertilizer_type = fertilizer_type
        # Different fertilizers could affect soil quality
        if fertilizer_type == "basic":
            self.soil_quality = min(2.0, self.soil_quality + 0.1)
    
    def get_save_data(self):
        """Get data for saving."""
        return {
            "tile_char": self.tile_char,
            "is_watered": self.is_watered,
            "soil_quality": self.soil_quality,
            "is_tilled": self.is_tilled,
            "last_watered_day": self.last_watered_day,
            "fertilizer_type": self.fertilizer_type
        }
    
    def load_save_data(self, data):
        """Load data from save."""
        self.tile_char = data.get("tile_char", self.tile_char)
        self.is_watered = data.get("is_watered", False)
        self.soil_quality = data.get("soil_quality", 1.0)
        self.is_tilled = data.get("is_tilled", False)
        self.last_watered_day = data.get("last_watered_day")
        self.fertilizer_type = data.get("fertilizer_type")

