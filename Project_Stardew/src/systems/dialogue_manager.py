import json
import os
import random

class DialogueManager:
    def __init__(self):
        self.data = self._load_data()

    def _load_data(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        data_path = os.path.join(base_dir, "data", "dialogue.json")
        
        print(f"[DialogueManager] Loading from: {data_path}") # <--- DEBUG LINE
        
        try:
            with open(data_path, 'r') as f:
                data = json.load(f)
                print(f"[DialogueManager] Loaded keys: {list(data.keys())}") # <--- DEBUG LINE
                return data
        except FileNotFoundError:
            print("ERROR: dialogue.json not found.")
            return {}

    def get_dialogue(self, npc_name, current_action):
        """
        Returns a string of dialogue based on what the NPC is doing.
        """
        if npc_name not in self.data:
            return "..."

        npc_lines = self.data[npc_name]
        
        # 1. Try to find lines for the specific action (e.g., "working")
        # We strip "go_to_" prefixes sometimes, but for now let's match exact keys
        if current_action in npc_lines:
            return random.choice(npc_lines[current_action])
        
        # 2. Fallback to default
        return random.choice(npc_lines.get("default", ["..."]))