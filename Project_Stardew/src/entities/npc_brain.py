from src.entities.npc_data import NPCData
from src.systems.schedule_manager import ScheduleManager

class NPCBrain:
    def __init__(self, name):
        self.name = name
        self.data = NPCData(name)
        self.scheduler = ScheduleManager()
        
        # The current thing the NPC is doing
        self.current_action = "idle"
        self.current_target = None
        
        # Decision tree tracking for visualization
        self.current_goal = "idle"
        self.decision_path = []  # List of decision steps: [(priority, reason, action), ...]
        self.current_reason = "Free Time"

    def think(self, game_hour, game_minute, is_raining):
        """
        The Main AI Loop. Call this every game minute.
        Priority:
        1. Schedule (Mandatory)
        2. Survival (Critical Needs)
        3. Personality (Desires)
        """
        
        # Reset decision path for this thinking cycle
        self.decision_path = []
        
        # --- 1. UPDATE NEEDS ---
        # Simulate time passing for stats (Hunger increases, Energy drops)
        self.data.update_needs(1) # 1 minute passed
        self.decision_path.append(("Update", "Time passed", "Needs decayed"))

        # --- 2. CHECK SCHEDULE (The "20%" Hard Anchors) ---
        mandatory_action = self.scheduler.get_mandatory_action(self.name, game_hour, is_raining)
        
        if mandatory_action:
            self.decision_path.append(("Priority 1", "Schedule Check", f"Mandatory: {mandatory_action}"))
            if self.current_action != mandatory_action:
                self.decide_new_action(mandatory_action, reason="Schedule", priority="Priority 1")
            else:
                self.current_goal = mandatory_action
                self.current_reason = "Schedule"
            return

        # --- 3. CHECK SURVIVAL (The "Needs" Override) ---
        # If no schedule, check if they are dying.
        self.decision_path.append(("Priority 2", "Survival Check", "No schedule conflict"))
        
        if self.data.stats['energy'] < 10:
            self.decision_path.append(("Priority 2", "Energy Critical", f"Energy: {self.data.stats['energy']:.1f}"))
            self.decide_new_action("emergency_sleep", reason="Exhaustion", priority="Priority 2")
            return
            
        if self.data.stats['hunger'] < 20:
            self.decision_path.append(("Priority 2", "Hunger Critical", f"Hunger: {self.data.stats['hunger']:.1f}"))
            self.decide_new_action("eat_food", reason="Starvation", priority="Priority 2")
            return

        # --- 4. CHECK PERSONALITY (The "80%" Alive Logic) ---
        # If they are free and healthy, what do they WANT to do?
        self.decision_path.append(("Priority 3", "Personality Check", "Healthy and free"))
        
        if self.data.stats['social'] < 30:
            # If lonely, go find people
            self.decision_path.append(("Priority 3", "Social Need", f"Social: {self.data.stats['social']:.1f}"))
            self.decide_new_action("wander_town_square", reason="Lonely", priority="Priority 3")
            return
            
        if self.data.stats['fun'] < 40:
            self.decision_path.append(("Priority 3", "Fun Need", f"Fun: {self.data.stats['fun']:.1f}"))
            self.decide_new_action("read_book", reason="Boredom", priority="Priority 3")
            return

        # Default State if nothing else matches
        self.decision_path.append(("Default", "No specific need", "All stats OK"))
        if self.current_action not in ["wander_randomly", "idle"]:
            self.decide_new_action("wander_randomly", reason="Free Time", priority="Default")
        else:
            self.current_goal = self.current_action
            self.current_reason = "Free Time"

    def decide_new_action(self, action_name, reason="", priority=""):
        """
        State Change Handler.
        In the future, this is where we trigger the Animation and Pathfinding.
        """
        # Only print if the action actually changes to reduce console spam
        if self.current_action != action_name:
            self.current_action = action_name
            self.current_goal = action_name
            self.current_reason = reason
            if priority:
                self.decision_path.append((priority, "Action Changed", f"{action_name} ({reason})"))
            print(f"[{self.name}] decided to: {action_name.upper()} ({reason})")
    
    def get_goal_path_string(self):
        """
        Returns a formatted string describing the current goal and decision path.
        Useful for debugging and visualization.
        
        Returns:
            str: Formatted string with goal and decision tree path
        """
        lines = []
        lines.append(f"Goal: {self.current_goal.upper()}")
        lines.append(f"Reason: {self.current_reason}")
        lines.append("Path:")
        
        if not self.decision_path:
            lines.append("  (No decisions yet)")
        else:
            for priority, step, detail in self.decision_path:
                lines.append(f"  [{priority}] {step}: {detail}")
        
        return "\n".join(lines)

# --- NO TEST BLOCK HERE ---
# We will test this using the "Grand Simulation" script below.