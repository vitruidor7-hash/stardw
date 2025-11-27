import json
import os

class ItemDatabase:
    """
    Centralized item database that loads item definitions from JSON.
    Provides lookup methods for item properties and validation.
    """
    
    _instance = None
    _items = None
    
    def __new__(cls):
        """Singleton pattern to ensure only one database instance exists."""
        if cls._instance is None:
            cls._instance = super(ItemDatabase, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize the database if not already loaded."""
        if ItemDatabase._items is None:
            ItemDatabase._items = self._load_items()
    
    def _load_items(self):
        """Load items from data/items.json file."""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        data_path = os.path.join(base_dir, "data", "items.json")
        
        try:
            with open(data_path, 'r') as f:
                items = json.load(f)
            print(f"[ItemDatabase] Loaded {len(items)} items from {data_path}")
            return items
        except FileNotFoundError:
            print(f"ERROR: items.json not found at {data_path}")
            return {}
        except json.JSONDecodeError as e:
            print(f"ERROR: Invalid JSON in items.json: {e}")
            return {}
        except Exception as e:
            print(f"ERROR loading items: {e}")
            return {}
    
    def get_item(self, item_id):
        """
        Get item data by ID.
        Returns the item dictionary or None if not found.
        """
        return ItemDatabase._items.get(item_id)
    
    def get_name(self, item_id):
        """
        Get display name for an item ID.
        Returns the name or the item_id if not found.
        """
        item = self.get_item(item_id)
        if item:
            return item.get("name", item_id)
        return item_id
    
    def is_valid(self, item_id):
        """Check if an item ID exists in the database."""
        return item_id in ItemDatabase._items
    
    def is_giftable(self, item_id):
        """Check if an item can be given as a gift."""
        item = self.get_item(item_id)
        return item and item.get("is_giftable", False)
    
    def is_plantable(self, item_id):
        """Check if an item is a seed that can be planted."""
        item = self.get_item(item_id)
        return item and item.get("is_plantable", False)
    
    def get_plant_result(self, item_id):
        """
        Get the item ID that results from planting a seed.
        Returns None if not a seed or no result defined.
        """
        item = self.get_item(item_id)
        if item and item.get("is_plantable", False):
            return item.get("plant_result")
        return None
    
    def get_type(self, item_id):
        """Get the type of an item (seed, crop, resource, etc.)."""
        item = self.get_item(item_id)
        if item:
            return item.get("type")
        return None
    
    def get_all_items(self):
        """Get all item IDs in the database."""
        return list(ItemDatabase._items.keys())
    
    def get_items_by_type(self, item_type):
        """Get all item IDs of a specific type."""
        return [item_id for item_id, item_data in ItemDatabase._items.items() 
                if item_data.get("type") == item_type]
    
    def get_items_by_property(self, property_name, value=True):
        """Get all item IDs that have a specific property set to a value."""
        return [item_id for item_id, item_data in ItemDatabase._items.items() 
                if item_data.get(property_name) == value]
    
    def find_by_name(self, name):
        """
        Find item ID by display name (for backward compatibility).
        Returns the first matching item ID or None.
        """
        for item_id, item_data in ItemDatabase._items.items():
            if item_data.get("name") == name:
                return item_id
        return None
    
    def create_tool(self, item_id):
        """
        Create a Tool instance from an item ID.
        Returns a Tool subclass instance, or None if the item is not a tool.
        """
        item = self.get_item(item_id)
        if not item:
            return None
        
        tool_class_name = item.get("tool_class")
        if not tool_class_name:
            return None
        
        # Import tool classes dynamically
        try:
            from src.items import Hoe, Seeds, WateringCan
            
            tool_classes = {
                "hoe": Hoe,
                "seeds": Seeds,
                "watering_can": WateringCan
            }
            
            tool_class = tool_classes.get(tool_class_name.lower())
            if tool_class:
                return tool_class(item_id, self)
        except ImportError as e:
            print(f"[ItemDatabase] Error importing tool classes: {e}")
        
        return None
    
    def is_tool(self, item_id):
        """Check if an item is a tool (has a tool_class property)."""
        item = self.get_item(item_id)
        return item and item.get("tool_class") is not None

