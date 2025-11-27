# NOTE: No imports from entities here! This prevents the cycle.
from src.core.item_loader import ItemDatabase

class Inventory:
    def __init__(self):
        # Dictionary: {"item_id": quantity} - uses item IDs from ItemDatabase
        self.items = {}
        self.item_db = ItemDatabase()

    def get_save_data(self):
        """Returns the dictionary for saving (item IDs)"""
        return self.items

    def load_save_data(self, data):
        """Restores data from save file"""
        self.items = data

    def add_item(self, item_id, count=1):
        """
        Add an item to inventory by item ID.
        Validates the item ID exists in the database.
        """
        if not self.item_db.is_valid(item_id):
            print(f"[Inventory] WARNING: Invalid item ID '{item_id}'")
            return False
        
        if item_id in self.items:
            self.items[item_id] += count
        else:
            self.items[item_id] = count
        
        item_name = self.item_db.get_name(item_id)
        print(f"[Inventory] Added {count} x {item_name}. Total: {self.items[item_id]}")
        return True

    def remove_item(self, item_id, count=1):
        """
        Remove an item from inventory by item ID.
        Returns True if successful, False otherwise.
        """
        if item_id in self.items:
            self.items[item_id] -= count
            
            # Clean up if empty
            if self.items[item_id] <= 0:
                del self.items[item_id]
            return True
        return False

    def has_item(self, item_id):
        """Check if inventory has the item (by item ID)."""
        return item_id in self.items and self.items[item_id] > 0
    
    def get_item_count(self, item_id):
        """Get the quantity of a specific item."""
        return self.items.get(item_id, 0)
    
    def get_item_name(self, item_id):
        """Get the display name for an item ID."""
        return self.item_db.get_name(item_id)
    
    def get_items_with_names(self):
        """
        Returns a list of tuples: [(item_id, item_name, quantity), ...]
        Useful for UI display.
        """
        return [(item_id, self.item_db.get_name(item_id), count) 
                for item_id, count in self.items.items()]

    def debug_print(self):
        """Print inventory contents with item names."""
        if not self.items:
            print("INVENTORY: (empty)")
        else:
            items_str = ", ".join([f"{self.item_db.get_name(id)} x{count}" 
                                  for id, count in self.items.items()])
            print(f"INVENTORY: {items_str}")