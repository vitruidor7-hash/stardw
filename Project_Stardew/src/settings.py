import pygame

# --- Game Constants ---
TITLE = "Project Stardew"
SCREEN_WIDTH = 1024  # Increased size (64 tiles wide)
SCREEN_HEIGHT = 768  # Increased size (48 tiles high)
FPS = 60

# --- Core Colors ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BG_COLOR = (40, 40, 40)  # Dark Grey background

# --- Terrain Palette ---
GREEN = (34, 139, 34)       # Forest Green (Grass)
WATER_COLOR = (64, 164, 223) # Light Blue (River)
SOIL_COLOR = (101, 67, 33)   # Dark Brown (Tilled Soil)
DIRT_COLOR = (160, 110, 60)  # Lighter Brown (Dirt Path)
WOOD_COLOR = (139, 69, 19)   # Sienna (Bridges)
WALL_COLOR = (20, 20, 20)    # Near Black (Obstacles)
HIGHLIGHT_COLOR = (255, 255, 0) # Yellow (Cursor)

# --- Configuration ---
TILESIZE = 16
PLAYER_SPEED = 200