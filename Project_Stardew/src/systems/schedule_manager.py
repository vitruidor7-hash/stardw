import json
import os

class ScheduleManager:
    def __init__(self):
        self.schedules = self._load_schedules()

    def _load_schedules(self):
        """Loads the raw schedule data from JSON"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        data_path = os.path.join(base_dir, "data", "schedules.json")
        
        try:
            with open(data_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print("ERROR: schedules.json not found.")
            return {}

    def get_mandatory_action(self, npc_name, hour, is_raining=False):
        """
        Returns the mandatory action string (e.g., 'teach_kids') if one exists.
        Returns None if the NPC is free to do whatever they want.
        """
        if npc_name not in self.schedules:
            return None

        npc_schedule = self.schedules[npc_name]

        # 1. Determine which schedule key to use (Weather overrides default)
        # (For now, we just stick to 'default' or 'raining')
        schedule_key = "raining" if is_raining and "raining" in npc_schedule else "default"
        
        daily_routine = npc_schedule.get(schedule_key, {})

        # 2. Check if there is a specific task for this exact hour
        # JSON keys are strings ("09"), so we convert our integer hour to string
        hour_str = f"{hour:02}" 

        if hour_str in daily_routine:
            return daily_routine[hour_str]

        # 3. Handling "Persistence" (Optional complexity for later)
        # If we wanted them to KEEP doing the task from 9am until 11am, we would need 
        # to look backwards. For now, we return specific hourly triggers.
        
        return None

# --- TEST BLOCK ---
if __name__ == "__main__":
    manager = ScheduleManager()
    
    print("--- 08:00 AM (Free Time) ---")
    action = manager.get_mandatory_action("Penny", 8)
    print(f"Penny is doing: {action}")  # Should be None

    print("\n--- 09:00 AM (Work Starts) ---")
    action = manager.get_mandatory_action("Penny", 9)
    print(f"Penny is doing: {action}")  # Should be 'go_to_library'
    
    print("\n--- 09:00 AM (But it is RAINING) ---")
    action = manager.get_mandatory_action("Penny", 9, is_raining=True)
    print(f"Penny is doing: {action}")  # Should be 'stay_home_reading'