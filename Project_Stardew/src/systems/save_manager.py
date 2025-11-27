import json
import os

class SaveManager:
    def __init__(self, game_instance):
        self.game = game_instance
        self.save_file = "save_game.json"

    def save_game(self):
        print("[SaveManager] Saving game...")
        
        # 1. Gather Data
        data = {
            "time": {
                "day": self.game.time_manager.day,
                "year": self.game.time_manager.year,
                "game_hours": self.game.time_manager.game_hours,
                "game_minutes": self.game.time_manager.game_minutes
            },
            "player": {
                "inventory": self.game.player.inventory.get_save_data(),
                "x": self.game.player.x,
                "y": self.game.player.y
            },
            "crops": self.game.crop_manager.get_save_data(),
            "map": self.game.map.map_data, # Saves the grid (Grass vs Dirt)
            "npcs": {
                "Penny": self.game.penny.get_save_data()
            }
        }
        
        # 2. Write to File
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        file_path = os.path.join(base_dir, self.save_file)
        
        try:
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=4)
            print("[SaveManager] Game Saved Successfully!")
        except Exception as e:
            print(f"[SaveManager] Error saving game: {e}")

    def load_game(self):
        print("[SaveManager] Loading game...")
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        file_path = os.path.join(base_dir, self.save_file)
        
        if not os.path.exists(file_path):
            print("[SaveManager] No save file found.")
            return

        try:
            with open(file_path, 'r') as f:
                data = json.load(f)

            # 3. Distribute Data
            
            # Time
            t_data = data["time"]
            self.game.time_manager.day = t_data["day"]
            self.game.time_manager.year = t_data["year"]
            self.game.time_manager.game_hours = t_data["game_hours"]
            self.game.time_manager.game_minutes = t_data["game_minutes"]
            
            # Player
            p_data = data["player"]
            self.game.player.x = p_data["x"]
            self.game.player.y = p_data["y"]
            self.game.player.inventory.load_save_data(p_data["inventory"])
            
            # Crops
            self.game.crop_manager.load_save_data(data["crops"])
            
            # Map - update both map_data and data to keep them in sync
            self.game.map.map_data = data["map"]
            self.game.map.data = data["map"]
            
            # NPCs
            if "Penny" in data["npcs"]:
                self.game.penny.load_save_data(data["npcs"]["Penny"])
                
            print("[SaveManager] Game Loaded Successfully!")
            
        except Exception as e:
            print(f"[SaveManager] Error loading game: {e}")