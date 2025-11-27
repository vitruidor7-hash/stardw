from abc import ABC, abstractmethod

class Tool(ABC):
    """
    Abstract base class for all tools and usable items.
    Tools define behavior when used on tiles in the world.
    """
    
    def __init__(self, item_id, item_db):
        """
        Initialize a tool.
        
        Args:
            item_id: The item ID from ItemDatabase
            item_db: Reference to ItemDatabase instance
        """
        self.item_id = item_id
        self.item_db = item_db
        self.name = item_db.get_name(item_id)
    
    @abstractmethod
    def on_use(self, game, tile_x, tile_y):
        """
        Called when the tool is used on a tile.
        
        Args:
            game: Reference to the Game instance
            tile_x: Grid X coordinate of the tile
            tile_y: Grid Y coordinate of the tile
            
        Returns:
            bool: True if the action was successful, False otherwise
        """
        pass
    
    def can_use_on(self, game, tile_x, tile_y):
        """
        Check if this tool can be used on the given tile.
        Override in subclasses for specific validation.
        
        Args:
            game: Reference to the Game instance
            tile_x: Grid X coordinate of the tile
            tile_y: Grid Y coordinate of the tile
            
        Returns:
            bool: True if the tool can be used, False otherwise
        """
        # Default: check if tile is in bounds
        if tile_y < 0 or tile_y >= len(game.map.map_data):
            return False
        if tile_x < 0 or tile_x >= len(game.map.map_data[0]):
            return False
        return True

