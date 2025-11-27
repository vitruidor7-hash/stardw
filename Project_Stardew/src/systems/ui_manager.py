import pygame
from src.settings import *

class UIManager:
    def __init__(self, game):
        self.game = game
        self.font = pygame.font.SysFont("Arial", 16)
        self.debug_font = pygame.font.SysFont("Arial", 12)
        
        # Config
        self.bar_height = 80
        self.slot_size = 50
        self.padding = 10
        self.bg_color = (50, 50, 50, 200) # Semi-transparent grey
        self.border_color = (200, 200, 200)
        self.highlight_color = (255, 215, 0) # Gold
        
        # Debug mode
        self.debug_mode = False

    def draw(self, surface):
        self.draw_clock(surface)
        self.draw_inventory_bar(surface)
        self.draw_debug_panel(surface)
        
        # Draw debug visualizations if enabled
        if self.debug_mode:
            self.draw_debug_visualizations(surface)

    def draw_clock(self, surface):
        # Draw Top Right Panel
        time_text = self.game.time_manager.get_formatted_time()
        
        # Background Box
        box_w, box_h = 200, 40
        box_x = SCREEN_WIDTH - box_w - 10
        box_y = 10
        
        s = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        s.fill(self.bg_color)
        surface.blit(s, (box_x, box_y))
        
        # Text
        txt_surf = self.font.render(time_text, True, (255, 255, 255))
        surface.blit(txt_surf, (box_x + 10, box_y + 10))

    def draw_inventory_bar(self, surface):
        # Draw Bottom Center
        # item_list is now [(item_id, count), ...] - need to convert IDs to names
        item_list = list(self.game.player.inventory.items.items()) 
        
        # Calculate width based on 5 slots minimum
        num_slots = max(5, len(item_list))
        bar_width = (self.slot_size + self.padding) * num_slots + self.padding
        
        bar_x = (SCREEN_WIDTH - bar_width) // 2
        bar_y = SCREEN_HEIGHT - self.bar_height
        
        # Draw Bar Background
        s = pygame.Surface((bar_width, self.bar_height), pygame.SRCALPHA)
        s.fill(self.bg_color)
        surface.blit(s, (bar_x, bar_y))
        
        # Draw Slots
        for i in range(num_slots):
            slot_x = bar_x + self.padding + (i * (self.slot_size + self.padding))
            slot_y = bar_y + self.padding
            
            # Slot Rect
            slot_rect = pygame.Rect(slot_x, slot_y, self.slot_size, self.slot_size)
            pygame.draw.rect(surface, (100, 100, 100), slot_rect)
            pygame.draw.rect(surface, self.border_color, slot_rect, 2)
            
            # Highlight Active Slot
            if i == self.game.player.selected_index:
                pygame.draw.rect(surface, self.highlight_color, slot_rect, 3)
            
            # Draw Item Info if it exists
            if i < len(item_list):
                item_id, count = item_list[i]
                # Get display name from ItemDatabase
                name = self.game.item_db.get_name(item_id)
                
                # 1. First letter of name as icon (Placeholder)
                icon_txt = self.font.render(name[0], True, (255, 255, 255))
                surface.blit(icon_txt, (slot_x + 15, slot_y + 10))
                
                # 2. Count at bottom right
                count_txt = self.font.render(str(count), True, (255, 255, 255))
                surface.blit(count_txt, (slot_x + 30, slot_y + 30))

    def draw_debug_panel(self, surface):
        # NPC Brain State - Basic info
        brain_text = f"Penny: {self.game.penny.brain.current_action.upper()}"
        brain_surf = self.font.render(brain_text, True, (200, 255, 200))
        
        s = pygame.Surface((300, 30), pygame.SRCALPHA)
        s.fill(self.bg_color)
        surface.blit(s, (10, 50))
        surface.blit(brain_surf, (15, 55))
        
        # Debug mode toggle indicator
        debug_text = f"Debug: {'ON' if self.debug_mode else 'OFF'} (Press F1)"
        debug_surf = self.debug_font.render(debug_text, True, (150, 150, 150))
        surface.blit(debug_surf, (10, 85))
        
        # If debug mode is on, show detailed goal/path info
        if self.debug_mode:
            goal_path_text = self.game.penny.brain.get_goal_path_string()
            lines = goal_path_text.split('\n')
            
            # Calculate panel size
            line_height = 14
            panel_height = len(lines) * line_height + 10
            panel_width = 400
            
            # Draw background panel
            s = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
            s.fill(self.bg_color)
            surface.blit(s, (10, 105))
            
            # Draw each line
            for i, line in enumerate(lines):
                color = (255, 255, 255) if i == 0 else (200, 255, 200) if i == 1 else (180, 180, 255)
                line_surf = self.debug_font.render(line, True, color)
                surface.blit(line_surf, (15, 110 + i * line_height))
    
    def draw_debug_visualizations(self, surface):
        """
        Draw debug visualizations like path lines, target markers, etc.
        """
        camera_offset = self.game.camera.get_offset()
        offset_x, offset_y = camera_offset
        
        # Draw line from NPC to target destination
        npc = self.game.penny
        npc_center = npc.rect.center
        npc_screen = (npc_center[0] + offset_x, npc_center[1] + offset_y)
        
        target_pos = npc.get_target_position()
        if target_pos:
            target_screen = (target_pos[0] + offset_x, target_pos[1] + offset_y)
            
            # Draw line from NPC to target
            pygame.draw.line(surface, (255, 100, 100), npc_screen, target_screen, 2)
            
            # Draw target marker
            pygame.draw.circle(surface, (255, 0, 0), target_screen, 5)
            pygame.draw.circle(surface, (255, 255, 255), target_screen, 5, 2)
        
        # Draw path nodes if pathfinding is active
        if npc.current_path:
            path_color = (100, 255, 100)
            for i, node in enumerate(npc.current_path):
                node_x = node[0] * TILESIZE + TILESIZE // 2 + offset_x
                node_y = node[1] * TILESIZE + TILESIZE // 2 + offset_y
                
                # Draw node
                pygame.draw.circle(surface, path_color, (node_x, node_y), 3)
                
                # Draw line to next node
                if i < len(npc.current_path) - 1:
                    next_node = npc.current_path[i + 1]
                    next_x = next_node[0] * TILESIZE + TILESIZE // 2 + offset_x
                    next_y = next_node[1] * TILESIZE + TILESIZE // 2 + offset_y
                    pygame.draw.line(surface, path_color, (node_x, node_y), (next_x, next_y), 1)
        
        # Draw wander target if active
        if npc.target_x is not None and npc.target_y is not None:
            wander_screen = (npc.target_x + offset_x, npc.target_y + offset_y)
            pygame.draw.circle(surface, (255, 200, 0), wander_screen, 4)
            pygame.draw.circle(surface, (255, 255, 255), wander_screen, 4, 1)