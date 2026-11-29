import customtkinter as ctk
from datetime import datetime
import sys
import os
import time

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from save_manager import SaveManager
from box_system import BoxSystem
from inventory import Inventory
from collection import Collection
from shop import Shop
from achievements import AchievementSystem
from animation import AnimationSystem
from ui import GameUI


class RandomBoxSimulator:
    """Main application class for Random Box Simulator."""
    
    def __init__(self):
        # Initialize save manager
        self.save_manager = SaveManager()
        
        # Initialize game systems
        self.box_system = BoxSystem(self.save_manager)
        self.inventory = Inventory(self.save_manager, self.box_system)
        self.collection = Collection(self.save_manager, self.box_system)
        self.shop = Shop(self.save_manager, self.box_system)
        self.achievements = AchievementSystem(
            self.save_manager, self.box_system, self.inventory, 
            self.collection, self.shop
        )
        self.animation = AnimationSystem(self.box_system)
        
        # Setup main window
        self.setup_window()
        
        # Initialize UI
        self.ui = GameUI(self)
        
        # Start play time tracking
        self.start_play_time_tracking()
        
        # Check for daily reward reset
        self.check_daily_reset()
    
    def setup_window(self):
        """Setup the main application window."""
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title("Random Box Simulator")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)
        
        # Center window
        self.center_window()
    
    def center_window(self):
        """Center the window on screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def start_play_time_tracking(self):
        """Start tracking play time."""
        player_data = self.save_manager.load_player_data()
        player_data["session_start"] = datetime.now().isoformat()
        self.save_manager.save_player_data(player_data)
        
        # The first minute is credited only after it has actually elapsed.
        self._last_play_time_update = time.monotonic()
        self.root.after(60000, self.update_play_time)
    
    def update_play_time(self):
        """Update play time statistics."""
        player_data = self.save_manager.load_player_data()
        session_start = player_data.get("session_start")
        
        if session_start:
            elapsed_seconds = int(time.monotonic() - self._last_play_time_update)
            if elapsed_seconds > 0:
                self._last_play_time_update += elapsed_seconds
                stats = player_data.get("statistics", {})
                stats["play_time"] = stats.get("play_time", 0) + elapsed_seconds
                player_data["statistics"] = stats
                self.save_manager.save_player_data(player_data)

                self.achievements.check_all_achievements()
        
        # Schedule next update
        self.root.after(60000, self.update_play_time)
    
    def check_daily_reset(self):
        """Check if daily statistics need to be reset."""
        from datetime import date
        
        player_data = self.save_manager.load_player_data()
        daily_reward = player_data.get("daily_reward", {})
        last_claimed = daily_reward.get("last_claimed")
        
        today = date.today().isoformat()
        
        if last_claimed and last_claimed != today:
            # Reset daily statistics
            self.achievements.reset_daily_stats()
    
    def run(self):
        """Start the application main loop."""
        self.ui.show()
        self.root.mainloop()
    
    def quit(self):
        """Handle application quit."""
        # Save any unsaved data
        self.save_manager.save_player_data(self.save_manager.load_player_data())
        self.root.destroy()


def main():
    """Main entry point."""
    app = RandomBoxSimulator()
    app.run()


if __name__ == "__main__":
    main()
