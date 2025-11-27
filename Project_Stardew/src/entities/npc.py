import pygame
import random
from src.settings import *
from src.entities.npc_brain import NPCBrain
from src.world.pathfinding import Pathfinder
from src.systems.dialogue_manager import DialogueManager

class NPC(pygame.sprite.Sprite):
    def __init__(self, name, x, y, map_ref):
        super().__init__()
        self.name = name
        self.map = map_ref
        
        # --- VISUALS ---
        self.image = pygame.Surface((TILESIZE, TILESIZE))
        self.image.fill((50, 200, 50)) # Green
        self.rect = self.image.get_rect()
        
        # Position
        self.x = float(x * TILESIZE)
        self.y = float(y * TILESIZE)
        self.rect.topleft = (int(self.x), int(self.y))
        
        # --- LOGIC ---
        self.brain = NPCBrain(name)
        self.speed = 60 
        
        # --- SYSTEMS ---
        self.pathfinder = Pathfinder(map_ref)
        self.dialogue_manager = DialogueManager()
        
        # --- MOVEMENT STATE ---
        self.current_path = []      # For A* Pathfinding (List of tuples)
        self.target_x = None        # For Random Wandering (Pixel coordinate)
        self.target_y = None        # For Random Wandering (Pixel coordinate)
        self.move_timer = 0         # Delay between wander steps
        
        self.last_minute = -1

    def update(self, dt, game_hour, game_minute, is_raining):
        # 1. Think (Once per game minute)
        if game_minute != self.last_minute:
            self.brain.think(game_hour, game_minute, is_raining)
            self.last_minute = game_minute
        
        # 2. Act
        action = self.brain.current_action
        
        if action == "wander_randomly":
            self.behavior_wander(dt)
        elif action.startswith("go_to_"):
            location_name = action.replace("go_to_", "")
            self.behavior_travel(dt, location_name)
        else:
            # Fallback for idle, sleeping, or unknown actions
            self.behavior_idle()

        # 3. Sync Physics
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def talk(self):
        """Returns a context-aware string"""
        current_action = self.brain.current_action
        line = self.dialogue_manager.get_dialogue(self.name, current_action)
        print(f"[{self.name} says]: {line}")
        return line

    # --- BEHAVIORS ---

    def behavior_idle(self):
        """Stand still and clear targets"""
        self.current_path = []
        self.target_x = None
        self.target_y = None

    def behavior_wander(self, dt):
        """Randomly walk to nearby tiles"""
        # Clear pathfinding data if we switched modes
        if self.current_path: 
            self.current_path = []

        # 1. Pick a target if we don't have one
        if self.target_x is None:
            self.move_timer -= dt
            if self.move_timer <= 0:
                self.pick_random_target()
                self.move_timer = 2.0 
            return

        # 2. Move towards target
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        
        distance = (dx**2 + dy**2)**0.5
        
        if distance < 2: 
            # Arrived
            self.target_x = None 
        else:
            # Normalize and Move
            dx = dx / distance
            dy = dy / distance
            
            new_x = self.x + dx * self.speed * dt
            new_y = self.y + dy * self.speed * dt
            
            # Collision Check
            if not self.map.is_solid(new_x, new_y):
                self.x = new_x
                self.y = new_y
            else:
                # Hit a wall? Give up.
                self.target_x = None 

    def pick_random_target(self):
        """Helper for wander behavior"""
        gx = int(self.x // TILESIZE)
        gy = int(self.y // TILESIZE)
        
        for _ in range(10):
            offset_x = random.randint(-3, 3)
            offset_y = random.randint(-3, 3)
            
            if offset_x == 0 and offset_y == 0: continue
            
            target_gx = gx + offset_x
            target_gy = gy + offset_y
            
            px = target_gx * TILESIZE
            py = target_gy * TILESIZE
            
            if not self.map.is_solid(px, py):
                self.target_x = px
                self.target_y = py
                return

    def behavior_travel(self, dt, location_name):
        """A* Pathfinding to a named location"""
        # TODO: Define LOCATIONS constant in settings.py or load from data file
        # For now, handle missing locations gracefully
        try:
            from src.settings import LOCATIONS
            if location_name not in LOCATIONS:
                # If location doesn't exist, just idle
                return
            dest = LOCATIONS[location_name]
        except (ImportError, AttributeError):
            # LOCATIONS not defined, just idle
            return
        
        # 1. Calculate Path if needed
        if not self.current_path:
            my_grid = (int(self.x // TILESIZE), int(self.y // TILESIZE))
            
            # If we are already there, stop
            if my_grid == dest: 
                return 
            
            # Calculate
            self.current_path = self.pathfinder.get_path(my_grid, dest)
            
            if not self.current_path: 
                return # No path found
        
        # 2. Follow Path
        if self.current_path:
            next_step = self.current_path[0]
            
            target_px = next_step[0] * TILESIZE
            target_py = next_step[1] * TILESIZE
            
            dx = target_px - self.x
            dy = target_py - self.y
            distance = (dx**2 + dy**2)**0.5
            
            if distance < 2:
                # Reached node, go to next
                self.current_path.pop(0)
            else:
                dx = dx / distance
                dy = dy / distance
                self.x += dx * self.speed * dt
                self.y += dy * self.speed * dt

    def get_target_position(self):
        """
        Get the current target destination position in world coordinates.
        Returns (x, y) tuple or None if no target.
        """
        # Check for pathfinding target
        if self.current_path:
            # Return the final destination of the path
            final_node = self.current_path[-1]
            return (final_node[0] * TILESIZE + TILESIZE // 2, 
                    final_node[1] * TILESIZE + TILESIZE // 2)
        
        # Check for wander target
        if self.target_x is not None and self.target_y is not None:
            return (self.target_x, self.target_y)
        
        return None
    
    def draw(self, surface, camera_offset=(0, 0)):
        """
        Draw the NPC with camera offset.
        
        Args:
            surface: Pygame surface to draw on
            camera_offset: (offset_x, offset_y) tuple for camera positioning
        """
        offset_x, offset_y = camera_offset
        draw_rect = self.rect.move(offset_x, offset_y)
        surface.blit(self.image, draw_rect)
    
    # --- SAVE SYSTEM HOOKS ---
    def get_save_data(self):
        return {
            "name": self.name,
            "x": self.x,
            "y": self.y,
            "stats": self.brain.data.stats,
            "friendship": self.brain.data.friendship_points
        }

    def load_save_data(self, data):
        self.x = data["x"]
        self.y = data["y"]
        self.rect.topleft = (int(self.x), int(self.y))
        self.brain.data.stats = data["stats"]
        self.brain.data.friendship_points = data["friendship"]