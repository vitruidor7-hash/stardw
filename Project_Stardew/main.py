import sys
import os

# Ensure Python can find the src folder
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.core.game import Game

if __name__ == "__main__":
    # Create the Game instance
    game = Game()
    
    # Start the Loop
    game.run()