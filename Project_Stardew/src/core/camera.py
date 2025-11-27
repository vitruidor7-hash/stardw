import pygame
from src.settings import SCREEN_WIDTH, SCREEN_HEIGHT

class Camera:
    """
    Camera system that follows a target with smoothing/lerp.
    Tracks the player's position and provides offset for rendering.
    """
    
    def __init__(self, target=None):
        """
        Initialize the camera.
        
        Args:
            target: The entity to follow (typically the player)
        """
        self.target = target
        
        # Camera position (world coordinates)
        self.x = 0.0
        self.y = 0.0
        
        # Smoothing factor (0.0 = instant, 1.0 = no movement)
        # Lower values = smoother/faster following
        self.lerp_speed = 0.1
        
        # Camera bounds (optional, can be None for no bounds)
        self.bounds = None  # (min_x, min_y, max_x, max_y)
        
        # Screen dimensions
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT
    
    def set_target(self, target):
        """Set the entity to follow."""
        self.target = target
    
    def set_bounds(self, min_x, min_y, max_x, max_y):
        """Set camera bounds to prevent following outside map."""
        self.bounds = (min_x, min_y, max_x, max_y)
    
    def set_lerp_speed(self, speed):
        """
        Set the smoothing speed.
        Lower values (0.05-0.15) = smoother following
        Higher values (0.2-0.5) = snappier following
        """
        self.lerp_speed = max(0.0, min(1.0, speed))
    
    def update(self, dt):
        """
        Update camera position to follow target.
        Should be called every frame.
        
        Args:
            dt: Delta time (seconds since last frame)
        """
        if not self.target:
            return
        
        # Get target position (center of target)
        if hasattr(self.target, 'rect'):
            target_x = self.target.rect.centerx
            target_y = self.target.rect.centery
        elif hasattr(self.target, 'x') and hasattr(self.target, 'y'):
            target_x = self.target.x + (getattr(self.target, 'width', 16) // 2)
            target_y = self.target.y + (getattr(self.target, 'height', 16) // 2)
        else:
            return
        
        # Calculate desired camera position (centered on target)
        desired_x = target_x - self.width // 2
        desired_y = target_y - self.height // 2
        
        # Apply lerp/smoothing
        self.x += (desired_x - self.x) * self.lerp_speed
        self.y += (desired_y - self.y) * self.lerp_speed
        
        # Apply bounds if set
        if self.bounds:
            min_x, min_y, max_x, max_y = self.bounds
            self.x = max(min_x, min(self.x, max_x - self.width))
            self.y = max(min_y, min(self.y, max_y - self.height))
    
    def get_offset(self):
        """
        Get the camera offset for rendering.
        Returns (offset_x, offset_y) tuple.
        All rendering should subtract this offset from world coordinates.
        """
        return (-int(self.x), -int(self.y))
    
    def world_to_screen(self, world_x, world_y):
        """
        Convert world coordinates to screen coordinates.
        
        Args:
            world_x: World X coordinate
            world_y: World Y coordinate
            
        Returns:
            (screen_x, screen_y) tuple
        """
        offset_x, offset_y = self.get_offset()
        return (world_x + offset_x, world_y + offset_y)
    
    def screen_to_world(self, screen_x, screen_y):
        """
        Convert screen coordinates to world coordinates.
        
        Args:
            screen_x: Screen X coordinate
            screen_y: Screen Y coordinate
            
        Returns:
            (world_x, world_y) tuple
        """
        offset_x, offset_y = self.get_offset()
        return (screen_x - offset_x, screen_y - offset_y)
    
    def is_visible(self, world_x, world_y, width=0, height=0):
        """
        Check if a world position is visible on screen.
        
        Args:
            world_x: World X coordinate
            world_y: World Y coordinate
            width: Width of the object (optional)
            height: Height of the object (optional)
            
        Returns:
            bool: True if visible
        """
        screen_x, screen_y = self.world_to_screen(world_x, world_y)
        return (screen_x + width >= 0 and screen_x <= self.width and
                screen_y + height >= 0 and screen_y <= self.height)

