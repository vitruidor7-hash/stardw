import pygame
import sys
import os
from src.settings import SCREEN_WIDTH, SCREEN_HEIGHT, TITLE, FPS, BG_COLOR, WHITE, BLACK, TILESIZE
from src.systems.time_manager import TimeManager
from src.world.tilemap import TileMap
from src.entities.player import Player
from src.entities.npc import NPC
from src.systems.cursor import Cursor
from src.systems.crop_manager import CropManager # <--- IMPORT ADDED
from src.systems.save_manager import SaveManager # <--- IMPORT ADDED
from src.systems.ui_manager import UIManager # <--- IMPORT ADDED
from src.core.item_loader import ItemDatabase # <--- IMPORT ADDED
from src.items.tool import Tool # <--- IMPORT ADDED
from src.core.camera import Camera # <--- IMPORT ADDED

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        # Systems
        self.time_manager = TimeManager()
        self.crop_manager = CropManager() # <--- INIT CROP MANAGER
        self.item_db = ItemDatabase() # <--- INIT ITEM DATABASE
        
        # World - Load map with correct path
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        map_path = os.path.join(base_dir, "data", "Maps", "Town.txt")
        self.map = TileMap(map_path)
        self.cursor = Cursor()
        
        # Entities
        self.player = Player(5, 5, self.map)
        self.penny = NPC("Penny", 8, 8, self.map)
        
        # Camera - follows player
        self.camera = Camera(self.player)
        self.camera.set_lerp_speed(0.1)  # Smooth following
        # Set camera bounds to map size
        self.camera.set_bounds(0, 0, self.map.width, self.map.height)
        # Save System
        self.save_manager = SaveManager(self) # <--- INIT SAVE MANAGER

        self.ui_manager = UIManager(self) # <--- INIT UI
        
        self.font = pygame.font.SysFont("Arial", 18)
        
        # Track the day to detect changes
        self.current_day = self.time_manager.day

    def run(self):
        while self.running:
            self.dt = self.clock.tick(FPS) / 1000.0
            self.events()
            self.update()
            self.draw()

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.quit()

                # --- KEYBINDS ---
                if event.key == pygame.K_F5:
                    self.save_manager.save_game()
                if event.key == pygame.K_F9:
                    self.save_manager.load_game()
                if event.key == pygame.K_F1:
                    # Toggle debug mode
                    self.ui_manager.debug_mode = not self.ui_manager.debug_mode
                    print(f"[Game] Debug mode: {'ON' if self.ui_manager.debug_mode else 'OFF'}")

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left Click
                    self.handle_interaction()

    def handle_interaction(self):
        mouse_pos = pygame.mouse.get_pos()
        # Convert screen coordinates to world coordinates for interaction
        world_x, world_y = self.camera.screen_to_world(mouse_pos[0], mouse_pos[1])
        gx, gy = self.cursor.get_hovered_tile()
        
        # 1. Get Active Item from Hotbar (returns item ID)
        active_item_id = self.player.get_active_item()
        if active_item_id:
            active_item_name = self.item_db.get_name(active_item_id)
            print(f"[Game] Using Item: {active_item_name}")

        # 2. Check Distance (in world coordinates) - only for world interactions
        player_center = self.player.rect.center
        dist = ((world_x - player_center[0])**2 + (world_y - player_center[1])**2)**0.5
        if dist > 80: 
            print("[Game] Too far!")
            return

        # 3. INTERACT WITH NPC (use facing tile instead of pixel distance)
        facing_tile = self.player.get_facing_tile()
        if facing_tile:
            facing_gx, facing_gy = facing_tile
            # Check if NPC is on the facing tile
            npc_gx = int(self.penny.x // TILESIZE)
            npc_gy = int(self.penny.y // TILESIZE)
            
            if npc_gx == facing_gx and npc_gy == facing_gy:
                # If we are holding a valid gift, give it
                if active_item_id and self.item_db.is_giftable(active_item_id):
                    self.player.inventory.remove_item(active_item_id)
                    # NPC gift system still uses display names for now (for compatibility with JSON)
                    active_item_name = self.item_db.get_name(active_item_id)
                    reaction = self.penny.brain.data.receive_gift(active_item_name)
                    print(f"[Game] Gave {active_item_name}. Reaction: {reaction}")
                else:
                    self.penny.talk()
                return

        # 4. INTERACT WITH WORLD
        if gy < len(self.map.map_data) and gx < len(self.map.map_data[0]):
            
            # Harvest Logic (Always allowed if clicking a mature crop, no tool needed)
            harvest_results = self.crop_manager.harvest_crop(gx, gy)
            if harvest_results:
                # harvest_results is a list of (item_id, quantity) tuples
                for item_id, quantity in harvest_results:
                    self.player.inventory.add_item(item_id, quantity)
                harvested_name = self.item_db.get_name(harvest_results[0][0])
                print(f"[Game] Harvested {harvested_name}!")
                return
            
            # 5. TOOL USAGE SYSTEM
            # If player has a tool selected, use it
            if active_item_id and self.item_db.is_tool(active_item_id):
                tool = self.item_db.create_tool(active_item_id)
                if tool:
                    if tool.on_use(self, gx, gy):
                        # Tool usage was successful
                        return
                    else:
                        # Tool couldn't be used here
                        print(f"[Game] Cannot use {tool.name} here!")
                        return
            
            # 6. DEFAULT INTERACTIONS (fallback for non-tool items or empty hands)
            # These are legacy behaviors that can be replaced by tools
            tile_type = self.map.map_data[gy][gx]
            
            # Default tilling (if no hoe tool, allow bare hands)
            if tile_type == 'G' or tile_type == '.':
                if not active_item_id:  # Only if no item selected
                    self.map.change_tile(gx, gy, 'H')
                    print(f"[Game] Tilled soil at ({gx}, {gy})")
                    return

    def update(self):
        self.time_manager.update(self.dt)
        
        # CHECK FOR NEW DAY (Growth Logic)
        if self.time_manager.day != self.current_day:
            self.current_day = self.time_manager.day
            self.crop_manager.advance_day() # <--- GROW CROPS
            print(f"[Game] It is now Day {self.current_day}. Crops have grown.")

        self.player.update(self.dt)
        self.penny.update(
            self.dt, 
            self.time_manager.game_hours, 
            self.time_manager.game_minutes, 
            is_raining=False
        )
        self.cursor.update(self.camera)
        
        # Update camera
        self.camera.update(self.dt)

    def draw(self):
        self.screen.fill(BG_COLOR)
        
        # Get camera offset for rendering
        camera_offset = self.camera.get_offset()
        
        if self.map:
            self.map.render(self.screen, camera_offset)
            
        # Draw Crops on top of map
        self.crop_manager.draw(self.screen, camera_offset) # <--- DRAW CROPS

        self.cursor.draw(self.screen, camera_offset)
        self.penny.draw(self.screen, camera_offset)
        self.player.draw(self.screen, camera_offset)

        self.ui_manager.draw(self.screen)
        
        pygame.display.flip()

    def draw_ui(self):
        time_text = self.time_manager.get_formatted_time()
        debug_surf = self.font.render(f"Time: {time_text}", True, WHITE)
        pygame.draw.rect(self.screen, BLACK, (5, 5, 250, 30))
        self.screen.blit(debug_surf, (10, 10))
        
        brain_text = f"Penny: {self.penny.brain.current_action.upper()}"
        brain_surf = self.font.render(brain_text, True, (200, 255, 200))
        pygame.draw.rect(self.screen, BLACK, (5, 40, 300, 30))
        self.screen.blit(brain_surf, (10, 40))

    def quit(self):
        pygame.quit()
        sys.exit()