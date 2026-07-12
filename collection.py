from typing import Dict, List, Optional, Tuple
from save_manager import SaveManager
from box_system import BoxSystem


class Collection:
    """Manages player collection book and progress tracking."""
    
    def __init__(self, save_manager: SaveManager, box_system: BoxSystem):
        self.save_manager = save_manager
        self.box_system = box_system
    
    def get_collection(self) -> List[str]:
        """Get list of discovered item IDs."""
        player_data = self.save_manager.load_player_data()
        return player_data.get("collection", [])
    
    def add_to_collection(self, item_id: str) -> bool:
        """Add item to collection if not already discovered."""
        player_data = self.save_manager.load_player_data()
        collection = player_data.get("collection", [])
        
        if item_id not in collection:
            collection.append(item_id)
            player_data["collection"] = collection
            
            # Update statistics
            stats = player_data.get("statistics", {})
            stats["items_collected"] = len(collection)
            player_data["statistics"] = stats
            
            return self.save_manager.save_player_data(player_data)
        
        return True  # Already in collection
    
    def has_item(self, item_id: str) -> bool:
        """Check if item is in collection."""
        collection = self.get_collection()
        return item_id in collection
    
    def get_collection_percentage(self) -> float:
        """Get collection completion percentage."""
        total_items = self.box_system.get_total_items_count()
        if total_items == 0:
            return 0.0
        
        collection = self.get_collection()
        return (len(collection) / total_items) * 100
    
    def get_collection_count(self) -> int:
        """Get number of items in collection."""
        return len(self.get_collection())
    
    def get_total_items_count(self) -> int:
        """Get total number of items in database."""
        return self.box_system.get_total_items_count()
    
    def get_missing_items(self) -> List[Dict]:
        """Get list of items not yet discovered."""
        all_items = self.box_system._load_items()
        collection = self.get_collection()
        
        missing = [item for item in all_items if item["id"] not in collection]
        return missing
    
    def get_missing_items_by_category(self, category: str) -> List[Dict]:
        """Get missing items in specific category."""
        missing = self.get_missing_items()
        return [item for item in missing if item["category"] == category]
    
    def get_missing_items_by_rarity(self, rarity: str) -> List[Dict]:
        """Get missing items of specific rarity."""
        missing = self.get_missing_items()
        return [item for item in missing if item["rarity"] == rarity]
    
    def get_discovered_items(self) -> List[Dict]:
        """Get list of discovered items with details."""
        collection = self.get_collection()
        discovered = []
        
        for item_id in collection:
            item = self.box_system.get_item_by_id(item_id)
            if item:
                discovered.append(item)
        
        return discovered
    
    def get_discovered_items_by_category(self, category: str) -> List[Dict]:
        """Get discovered items in specific category."""
        discovered = self.get_discovered_items()
        return [item for item in discovered if item["category"] == category]
    
    def get_discovered_items_by_rarity(self, rarity: str) -> List[Dict]:
        """Get discovered items of specific rarity."""
        discovered = self.get_discovered_items()
        return [item for item in discovered if item["rarity"] == rarity]
    
    def get_rarity_completion(self) -> Dict[str, Dict[str, any]]:
        """Get completion status for each rarity."""
        rarities = self.box_system.get_all_rarities()
        completion = {}
        
        for rarity in rarities:
            rarity_name = rarity["name"]
            total = self.box_system.get_items_by_rarity_count(rarity_name)
            discovered = len(self.get_discovered_items_by_rarity(rarity_name))
            
            completion[rarity_name] = {
                "total": total,
                "discovered": discovered,
                "percentage": (discovered / total * 100) if total > 0 else 0,
                "complete": discovered == total
            }
        
        return completion
    
    def get_category_completion(self) -> Dict[str, Dict[str, any]]:
        """Get completion status for each category."""
        categories = self.box_system.get_categories()
        completion = {}
        
        for category in categories:
            category_items = self.box_system.get_items_by_category(category)
            total = len(category_items)
            discovered = len(self.get_discovered_items_by_category(category))
            
            completion[category] = {
                "total": total,
                "discovered": discovered,
                "percentage": (discovered / total * 100) if total > 0 else 0,
                "complete": discovered == total
            }
        
        return completion
    
    def is_rarity_complete(self, rarity: str) -> bool:
        """Check if all items of a rarity are collected."""
        completion = self.get_rarity_completion()
        return completion.get(rarity, {}).get("complete", False)
    
    def is_category_complete(self, category: str) -> bool:
        """Check if all items in a category are collected."""
        completion = self.get_category_completion()
        return completion.get(category, {}).get("complete", False)
    
    def get_completed_rarities(self) -> List[str]:
        """Get list of completed rarities."""
        completion = self.get_rarity_completion()
        return [r for r, data in completion.items() if data["complete"]]
    
    def get_completed_categories(self) -> List[str]:
        """Get list of completed categories."""
        completion = self.get_category_completion()
        return [c for c, data in completion.items() if data["complete"]]
    
    def get_collection_summary(self) -> Dict[str, any]:
        """Get overall collection summary."""
        return {
            "total_items": self.get_total_items_count(),
            "collected_items": self.get_collection_count(),
            "percentage": self.get_collection_percentage(),
            "missing_items": len(self.get_missing_items()),
            "completed_rarities": len(self.get_completed_rarities()),
            "completed_categories": len(self.get_completed_categories())
        }
    
    def get_recent_discoveries(self, limit: int = 10) -> List[Dict]:
        """Get recently discovered items (from end of collection list)."""
        collection = self.get_collection()
        recent_ids = collection[-limit:] if len(collection) > limit else collection
        
        recent_items = []
        for item_id in reversed(recent_ids):
            item = self.box_system.get_item_by_id(item_id)
            if item:
                recent_items.append(item)
        
        return recent_items
    
    def get_rarest_discovered(self) -> Optional[Dict]:
        """Get the rarest item in collection."""
        discovered = self.get_discovered_items()
        if not discovered:
            return None
        
        rarity_order = {
            "Common": 0, "Uncommon": 1, "Rare": 2, "Epic": 3,
            "Legendary": 4, "Mythic": 5, "Ancient": 6, "Divine": 7,
            "Celestial": 8, "Secret": 9
        }
        
        rarest = max(discovered, key=lambda x: rarity_order.get(x["rarity"], 0))
        return rarest
    
    def get_highest_value_discovered(self) -> Optional[Dict]:
        """Get the highest value item in collection."""
        discovered = self.get_discovered_items()
        if not discovered:
            return None
        
        return max(discovered, key=lambda x: x["value"])
    
    def filter_collection_by_rarity(self, rarity: str) -> List[Dict]:
        """Filter discovered items by rarity."""
        return self.get_discovered_items_by_rarity(rarity)
    
    def filter_collection_by_category(self, category: str) -> List[Dict]:
        """Filter discovered items by category."""
        return self.get_discovered_items_by_category(category)
    
    def search_collection(self, query: str) -> List[Dict]:
        """Search discovered items by name."""
        discovered = self.get_discovered_items()
        query = query.lower()
        
        return [item for item in discovered if query in item["name"].lower()]
    
    def sort_collection_by_value(self, descending: bool = True) -> List[Dict]:
        """Sort discovered items by value."""
        discovered = self.get_discovered_items()
        return sorted(discovered, key=lambda x: x["value"], reverse=descending)
    
    def sort_collection_by_name(self, ascending: bool = True) -> List[Dict]:
        """Sort discovered items by name."""
        discovered = self.get_discovered_items()
        return sorted(discovered, key=lambda x: x["name"].lower(), reverse=not ascending)
