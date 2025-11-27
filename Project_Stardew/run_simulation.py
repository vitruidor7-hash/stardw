import time
import sys
import os

# Ensure Python can find our src folder
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.systems.time_manager import TimeManager
from src.entities.npc_brain import NPCBrain

def run_day_simulation():
    print("--- STARTING EPOCH 1 SIMULATION ---")
    
    # 1. Setup Systems
    clock = TimeManager()
    clock.REAL_SECONDS_PER_GAME_MINUTE = 0.05 # Run FAST for testing
    
    # 2. Setup Entities
    # We initialize Penny. She has the brain, which loads the data and schedule.
    penny_ai = NPCBrain("Penny")
    alex_ai = NPCBrain("Alex")

    print(f"Loaded: {penny_ai.name} | {penny_ai.data.profile['description']}")
    print(f"Loaded: {alex_ai.name} | {alex_ai.data.profile['description']}")
    print("-----------------------------------")
    
    # 3. The Game Loop (Invisible)
    try:
        while True:
            # Tick the clock manually for this test
            # In the real game, this happens in game.update()
            
            # We bypass the real-time wait to make the simulation instant in console
            clock.game_minutes += 1
            if clock.game_minutes >= 60:
                clock.game_minutes = 0
                clock.game_hours += 1
                print(f"\n--- {clock.get_formatted_time()} ---")

            if clock.game_hours >= 24:
                clock.game_hours = 0
                clock._advance_day()
                print("\n\n=== NEW DAY STARTED ===")
                # Pause to let you read the logs
                time.sleep(2) 

            # --- THE AI UPDATE ---
            # Every minute, we ask the Brains to think
            penny_ai.think(clock.game_hours, clock.game_minutes, is_raining=False)
            alex_ai.think(clock.game_hours, clock.game_minutes, is_raining=False)

            # Small delay so the text doesn't fly by too fast
            time.sleep(0.05)

    except KeyboardInterrupt:
        print("\nSimulation Stopped.")

if __name__ == "__main__":
    run_day_simulation()