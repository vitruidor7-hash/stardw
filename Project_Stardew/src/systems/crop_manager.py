import pygame
import json
import os
from src.settings import *

class CropManager:
    def __init__(self):
        # Dictionary to store crops: {(x, y): {data}}
        self.crops = {}
        
        # Load crop definitions from JSON
        self.crop_definitions = self._load_crop_definitions()
    
    def _load_crop_definitions(self):
        """Load crop definitions from data/crops.json"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        data_path = os.path.join(base_dir, "data", "crops.json")
        
        try:
            with open(data_path, 'r') as f:
                definitions = json.load(f)
            print(f"[CropManager] Loaded {len(definitions)} crop definitions from {data_path}")
            return definitions
        except FileNotFoundError:
            print(f"ERROR: crops.json not found at {data_path}")
            return {}
        except json.JSONDecodeError as e:
            print(f"ERROR: Invalid JSON in crops.json: {e}")
            return {}
        except Exception as e:
            print(f"ERROR loading crop definitions: {e}")
            return {}
    
    def get_crop_definition(self, crop_id):
        """Get crop definition by crop ID"""
        return self.crop_definitions.get(crop_id)
    
    def get_stage_info(self, crop_id, age):
        """
        Get the current stage information for a crop based on its age.
        Returns a dict with stage name, color, and radius.
        """
        definition = self.get_crop_definition(crop_id)
        if not definition:
            # Fallback to default
            return {
                "name": "seed",
                "color": (150, 150, 100),
                "radius": 4
            }
        
        stages = definition.get("stages", [])
        if not stages:
            return {
                "name": "seed",
                "color": (150, 150, 100),
                "radius": 4
            }
        
        # Find the appropriate stage based on day threshold
        current_stage = stages[0]  # Default to first stage
        for stage in stages:
            if age >= stage.get("day_threshold", 0):
                current_stage = stage
            else:
                break
        
        return {
            "name": current_stage.get("name", "seed"),
            "color": tuple(current_stage.get("color", [150, 150, 100])),
            "radius": current_stage.get("radius", 4)
        }

    def get_save_data(self):
        # Convert dictionary keys from Tuple (1, 2) to String "1,2"
        save_data = {}
        for pos, data in self.crops.items():
            key = f"{pos[0]},{pos[1]}" 
            save_data[key] = data
        return save_data

    def load_save_data(self, data):
        self.crops = {}
        for key, crop_info in data.items():
            # Convert String "1,2" back to Tuple (1, 2)
            try:
                x, y = map(int, key.split(','))
                self.crops[(x, y)] = crop_info
            except ValueError:
                print(f"[CropManager] Error loading crop at {key}")

    def plant_crop(self, x, y, crop_type_id="turnip"):
        """
        Plant a crop at the given position.
        crop_type_id: Item ID from ItemDatabase (e.g., "turnip")
        Returns True if successful, False otherwise.
        """
        if (x, y) in self.crops:
            return False # Failed to plant
        
        # Validate crop definition exists
        if crop_type_id not in self.crop_definitions:
            print(f"[CropManager] WARNING: No definition found for crop '{crop_type_id}'")
            return False

        definition = self.crop_definitions[crop_type_id]
        
        self.crops[(x, y)] = {
            "type": crop_type_id,  # Store item ID
            "age": 0,
            "stage": "seed",  # Initial stage
            "days_to_mature": definition.get("days_to_mature", 3),
            "requires_water": definition.get("requires_water", False),
            "watered": False
        }
        print(f"[Crop] Planted {crop_type_id} at ({x}, {y})")
        return True

    def harvest_crop(self, x, y):
        """
        Removes the crop if it is mature and returns harvest results.
        Returns a list of (item_id, quantity) tuples, or None if not harvestable.
        """
        if (x, y) not in self.crops:
            return None
            
        crop = self.crops[(x, y)]
        crop_id = crop["type"]
        definition = self.get_crop_definition(crop_id)
        
        if not definition:
            return None
        
        # Check if crop is mature
        stage_info = self.get_stage_info(crop_id, crop["age"])
        if stage_info["name"] != "mature":
            return None  # Not ready yet
        
        # Get harvest data from definition
        harvest_data = definition.get("harvest", {})
        item_id = harvest_data.get("item_id", crop_id)
        
        # Calculate quantity (support for random ranges)
        min_qty = harvest_data.get("min_quantity", 1)
        max_qty = harvest_data.get("max_quantity", harvest_data.get("quantity", 1))
        import random
        quantity = random.randint(min_qty, max_qty)
        
        # Remove crop from ground
        del self.crops[(x, y)]
        
        print(f"[Crop] Harvested {quantity}x {item_id} at ({x}, {y})")
        
        # Return list of (item_id, quantity) tuples for multiple yields
        return [(item_id, quantity)]

    def advance_day(self):
        """Advance all crops by one day and update their stages"""
        print("[CropManager] Growing crops...")
        
        for pos, crop in self.crops.items():
            crop["age"] += 1
            
            # Update stage based on age using crop definition
            crop_id = crop["type"]
            stage_info = self.get_stage_info(crop_id, crop["age"])
            crop["stage"] = stage_info["name"]
            
            # Reset watering status for next day
            if crop.get("requires_water", False):
                crop["watered"] = False

    def draw(self, surface, camera_offset=(0, 0)):
        """
        Draw all crops using their stage-specific visual data.
        
        Args:
            surface: Pygame surface to draw on
            camera_offset: (offset_x, offset_y) tuple for camera positioning
        """
        offset_x, offset_y = camera_offset
        
        for pos, crop in self.crops.items():
            x, y = pos
            pixel_x = x * TILESIZE + offset_x
            pixel_y = y * TILESIZE + offset_y
            
            # Skip if outside viewport (optimization)
            if pixel_x + TILESIZE < 0 or pixel_x > surface.get_width():
                continue
            if pixel_y + TILESIZE < 0 or pixel_y > surface.get_height():
                continue
            
            # Get stage info from crop definition
            crop_id = crop["type"]
            stage_info = self.get_stage_info(crop_id, crop["age"])
            
            color = stage_info["color"]
            radius = stage_info["radius"]
            
            center = (pixel_x + TILESIZE // 2, pixel_y + TILESIZE // 2)
            
            pygame.draw.circle(surface, color, center, radius)