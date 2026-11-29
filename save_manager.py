import json
import os
from datetime import datetime
from typing import Dict, Any, Optional


class SaveManager:
    """Manages saving and loading player data from JSON files."""
    
    def __init__(self, save_dir: Optional[str] = None):
        self.save_dir = save_dir if save_dir is not None else os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "database"
        )
        self.player_file = os.path.join(self.save_dir, "player.json")
        self.items_file = os.path.join(self.save_dir, "items.json")
        self.boxes_file = os.path.join(self.save_dir, "boxes.json")
        self.achievements_file = os.path.join(self.save_dir, "achievements.json")
        self.rarities_file = os.path.join(self.save_dir, "rarities.json")
        
        # Cache for loaded data
        self._items_cache = None
        self._boxes_cache = None
        self._achievements_cache = None
        self._rarities_cache = None
        self._player_cache = None
    
    def load_player_data(self) -> Dict[str, Any]:
        """Load player data from JSON file."""
        if self._player_cache is not None:
            return self._player_cache
        
        try:
            with open(self.player_file, 'r') as f:
                self._player_cache = json.load(f)
            return self._player_cache
        except FileNotFoundError:
            # Return default player data if file doesn't exist
            self._player_cache = self._get_default_player_data()
            self.save_player_data(self._player_cache)
            return self._player_cache
        except json.JSONDecodeError:
            print(f"Error decoding {self.player_file}, using defaults")
            self._player_cache = self._get_default_player_data()
            return self._player_cache
    
    def save_player_data(self, data: Dict[str, Any]) -> bool:
        """Save player data to JSON file."""
        try:
            with open(self.player_file, 'w') as f:
                json.dump(data, f, indent=2)
            self._player_cache = data
            return True
        except Exception as e:
            print(f"Error saving player data: {e}")
            return False
    
    def load_items(self) -> Dict[str, Any]:
        """Load items data from JSON file."""
        if self._items_cache is not None:
            return self._items_cache
        
        try:
            with open(self.items_file, 'r') as f:
                data = json.load(f)
            self._items_cache = data
            return data
        except FileNotFoundError:
            print(f"Error: {self.items_file} not found")
            return {"items": []}
        except json.JSONDecodeError:
            print(f"Error decoding {self.items_file}")
            return {"items": []}
    
    def load_boxes(self) -> Dict[str, Any]:
        """Load boxes data from JSON file."""
        if self._boxes_cache is not None:
            return self._boxes_cache
        
        try:
            with open(self.boxes_file, 'r') as f:
                data = json.load(f)
            self._boxes_cache = data
            return data
        except FileNotFoundError:
            print(f"Error: {self.boxes_file} not found")
            return {"boxes": []}
        except json.JSONDecodeError:
            print(f"Error decoding {self.boxes_file}")
            return {"boxes": []}
    
    def load_achievements(self) -> Dict[str, Any]:
        """Load achievements data from JSON file."""
        if self._achievements_cache is not None:
            return self._achievements_cache
        
        try:
            with open(self.achievements_file, 'r') as f:
                data = json.load(f)
            self._achievements_cache = data
            return data
        except FileNotFoundError:
            print(f"Error: {self.achievements_file} not found")
            return {"achievements": []}
        except json.JSONDecodeError:
            print(f"Error decoding {self.achievements_file}")
            return {"achievements": []}
    
    def load_rarities(self) -> Dict[str, Any]:
        """Load rarities data from JSON file."""
        if self._rarities_cache is not None:
            return self._rarities_cache
        
        try:
            with open(self.rarities_file, 'r') as f:
                data = json.load(f)
            self._rarities_cache = data
            return data
        except FileNotFoundError:
            print(f"Error: {self.rarities_file} not found")
            return {"rarities": []}
        except json.JSONDecodeError:
            print(f"Error decoding {self.rarities_file}")
            return {"rarities": []}
    
    def reload_data(self):
        """Reload all data from files (clears cache)."""
        self._items_cache = None
        self._boxes_cache = None
        self._achievements_cache = None
        self._rarities_cache = None
        self._player_cache = None
    
    def _get_default_player_data(self) -> Dict[str, Any]:
        """Return default player data structure."""
        return {
            "coin": 1000,
            "inventory": {},
            "collection": [],
            "achievements": [],
            "settings": {
                "sound_enabled": True,
                "animation_enabled": True,
                "theme": "dark"
            },
            "statistics": {
                "total_boxes_opened": 0,
                "total_coin_earned": 0,
                "coin_spent": 0,
                "highest_value_item": 0,
                "most_opened_box": "",
                "most_common_rarity": "",
                "most_rare_rarity": "",
                "play_time": 0,
                "items_collected": 0,
                "items_sold": 0,
                "daily_boxes_opened": 0,
                "session_boxes_opened": 0,
                "box_opened_counts": {},
                "rarity_counts": {},
                "daily_rarity_counts": {},
                "category_counts": {},
                "total_sell_value": 0,
                "daily_rewards_claimed": 0,
                "daily_streak": 0,
                "last_daily_reward": None,
                "achievements_unlocked": 0
            },
            "daily_reward": {
                "last_claimed": None,
                "streak": 0
            },
            "session_start": None
        }
    
    def backup_save(self) -> bool:
        """Create a backup of the current player save."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(
                self.save_dir, 
                f"player_backup_{timestamp}.json"
            )
            player_data = self.load_player_data()
            with open(backup_file, 'w') as f:
                json.dump(player_data, f, indent=2)
            return True
        except Exception as e:
            print(f"Error creating backup: {e}")
            return False
    
    def reset_save(self) -> bool:
        """Reset player data to defaults."""
        try:
            default_data = self._get_default_player_data()
            return self.save_player_data(default_data)
        except Exception as e:
            print(f"Error resetting save: {e}")
            return False
