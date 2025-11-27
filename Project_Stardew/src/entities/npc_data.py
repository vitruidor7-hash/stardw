import json
import os

class NPCData:
    def __init__(self, name):
        self.name = name
        self.profile = self._load_profile(name)
        self.stats = self.profile.get('base_stats', {}).copy()
        self.decay_rates = self.profile.get('decay_rates', {})
        
        # NEW: Social Stats
        self.friendship_points = 0
        self.gift_preferences = self.profile.get('friendship', {})

    def _load_profile(self, name):
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        data_path = os.path.join(base_dir, "data", "npc_profiles.json")
        
        try:
            with open(data_path, 'r') as f:
                all_data = json.load(f)
            return all_data.get(name, {})
        except Exception as e:
            print(f"ERROR loading NPC Data: {e}")
            return {}

    def update_needs(self, game_minutes_passed):
        for stat, rate in self.decay_rates.items():
            self.stats[stat] -= rate * game_minutes_passed
            self.stats[stat] = max(0, min(100, self.stats[stat]))

    def receive_gift(self, item_name):
        """
        Calculates point change based on item.
        Returns a reaction string ("love", "like", "hate", "neutral").
        """
        loves = self.gift_preferences.get("loves", [])
        likes = self.gift_preferences.get("likes", [])
        hates = self.gift_preferences.get("hates", [])
        
        if item_name in loves:
            self.friendship_points += 80
            return "love"
        elif item_name in likes:
            self.friendship_points += 45
            return "like"
        elif item_name in hates:
            self.friendship_points -= 20
            return "hate"
        else:
            self.friendship_points += 20
            return "neutral"
            
    def debug_print(self):
        status = " | ".join([f"{k}: {v:.1f}" for k, v in self.stats.items()])
        print(f"[{self.name}] Heart: {self.friendship_points} | {status}")