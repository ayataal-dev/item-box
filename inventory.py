from typing import Dict, List, Optional, Tuple
from save_manager import SaveManager
from box_system import BoxSystem


class Inventory:
    """Manages player inventory with search, filter, and sort capabilities."""
    
    def __init__(self, save_manager: SaveManager, box_system: BoxSystem):
        self.save_manager = save_manager
        self.box_system = box_system
    
    def get_inventory(self) -> Dict[str, int]:
        """Get player inventory (item_id: count)."""
        player_data = self.save_manager.load_player_data()
        return player_data.get("inventory", {})
    
    def add_item(self, item_id: str, count: int = 1) -> bool:
        """Add item(s) to inventory."""
        if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
            return False
        player_data = self.save_manager.load_player_data()
        inventory = player_data.get("inventory", {})
        
        inventory[item_id] = inventory.get(item_id, 0) + count
        player_data["inventory"] = inventory
        
        return self.save_manager.save_player_data(player_data)
    
    def remove_item(self, item_id: str, count: int = 1) -> bool:
        """Remove item(s) from inventory."""
        if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
            return False
        player_data = self.save_manager.load_player_data()
        inventory = player_data.get("inventory", {})
        
        if item_id not in inventory or inventory[item_id] < count:
            return False
        
        inventory[item_id] -= count
        if inventory[item_id] <= 0:
            del inventory[item_id]
        
        player_data["inventory"] = inventory
        return self.save_manager.save_player_data(player_data)
    
    def get_item_count(self, item_id: str) -> int:
        """Get count of specific item in inventory."""
        inventory = self.get_inventory()
        return inventory.get(item_id, 0)
    
    def get_total_items(self) -> int:
        """Get total number of items in inventory (including duplicates)."""
        inventory = self.get_inventory()
        return sum(inventory.values())
    
    def get_unique_items_count(self) -> int:
        """Get number of unique items in inventory."""
        inventory = self.get_inventory()
        return len(inventory)
    
    def get_inventory_items_with_details(self) -> List[Dict]:
        """Get inventory items with full item details."""
        inventory = self.get_inventory()
        items_with_details = []
        
        for item_id, count in inventory.items():
            item = self.box_system.get_item_by_id(item_id)
            if item:
                item_copy = item.copy()
                item_copy["count"] = count
                items_with_details.append(item_copy)
        
        return items_with_details
    
    def search_items(self, query: str) -> List[Dict]:
        """Search items by name."""
        items = self.get_inventory_items_with_details()
        query = query.lower()
        
        return [item for item in items if query in item["name"].lower()]
    
    def filter_by_rarity(self, rarity: str) -> List[Dict]:
        """Filter inventory items by rarity."""
        items = self.get_inventory_items_with_details()
        return [item for item in items if item["rarity"] == rarity]
    
    def filter_by_category(self, category: str) -> List[Dict]:
        """Filter inventory items by category."""
        items = self.get_inventory_items_with_details()
        return [item for item in items if item["category"] == category]
    
    def sort_by_value(self, descending: bool = True) -> List[Dict]:
        """Sort inventory items by value."""
        items = self.get_inventory_items_with_details()
        return sorted(items, key=lambda x: x["value"], reverse=descending)
    
    def sort_by_name(self, ascending: bool = True) -> List[Dict]:
        """Sort inventory items by name."""
        items = self.get_inventory_items_with_details()
        return sorted(items, key=lambda x: x["name"].lower(), reverse=not ascending)
    
    def sort_by_rarity(self) -> List[Dict]:
        """Sort inventory items by rarity (Common to Secret)."""
        rarity_order = {
            "Common": 0, "Uncommon": 1, "Rare": 2, "Epic": 3,
            "Legendary": 4, "Mythic": 5, "Ancient": 6, "Divine": 7,
            "Celestial": 8, "Secret": 9
        }
        items = self.get_inventory_items_with_details()
        return sorted(items, key=lambda x: rarity_order.get(x["rarity"], 0))
    
    def get_duplicates(self) -> List[Dict]:
        """Get items with count > 1."""
        items = self.get_inventory_items_with_details()
        return [item for item in items if item["count"] > 1]
    
    def get_duplicates_by_rarity(self, rarity: str) -> List[Dict]:
        """Get duplicate items of specific rarity."""
        items = self.get_duplicates()
        return [item for item in items if item["rarity"] == rarity]
    
    def sell_item(self, item_id: str, count: int = 1) -> Tuple[bool, int]:
        """
        Sell item(s) and return (success, coins_earned).
        """
        if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
            return False, 0
        item = self.box_system.get_item_by_id(item_id)
        if not item:
            return False, 0

        from copy import deepcopy
        player_data = deepcopy(self.save_manager.load_player_data())
        inventory = player_data.get("inventory", {})
        current_count = inventory.get(item_id, 0)
        if current_count < count:
            return False, 0

        sell_price = item.get("sell_price", 0)
        total_coins = sell_price * count

        inventory[item_id] = current_count - count
        if inventory[item_id] == 0:
            del inventory[item_id]
        player_data["inventory"] = inventory
        player_data["coin"] = player_data.get("coin", 0) + total_coins

        stats = player_data.get("statistics", {})
        stats["items_sold"] = stats.get("items_sold", 0) + count
        stats["total_sell_value"] = stats.get("total_sell_value", 0) + total_coins
        stats["total_coin_earned"] = stats.get("total_coin_earned", 0) + total_coins
        player_data["statistics"] = stats

        if not self.save_manager.save_player_data(player_data):
            return False, 0
        return True, total_coins
    
    def sell_all_duplicates(self) -> int:
        """Sell all duplicate items and return total coins earned."""
        duplicates = self.get_duplicates()
        total_coins = 0
        
        for item in duplicates:
            # Keep 1, sell the rest
            sell_count = item["count"] - 1
            if sell_count > 0:
                success, coins = self.sell_item(item["id"], sell_count)
                if success:
                    total_coins += coins
        
        return total_coins
    
    def sell_all_by_rarity(self, rarity: str) -> int:
        """Sell all items of specific rarity and return total coins earned."""
        items = self.filter_by_rarity(rarity)
        total_coins = 0
        
        for item in items:
            success, coins = self.sell_item(item["id"], item["count"])
            if success:
                total_coins += coins
        
        return total_coins
    
    def get_inventory_value(self) -> int:
        """Get total value of all items in inventory."""
        items = self.get_inventory_items_with_details()
        total_value = sum(item["value"] * item["count"] for item in items)
        return total_value
    
    def get_inventory_sell_value(self) -> int:
        """Get total sell value of all items in inventory."""
        items = self.get_inventory_items_with_details()
        total_sell_value = sum(item["sell_price"] * item["count"] for item in items)
        return total_sell_value
    
    def has_item(self, item_id: str) -> bool:
        """Check if player has item."""
        return self.get_item_count(item_id) > 0
    
    def get_rarity_counts(self) -> Dict[str, int]:
        """Get count of items per rarity in inventory."""
        items = self.get_inventory_items_with_details()
        rarity_counts = {}
        
        for item in items:
            rarity = item["rarity"]
            rarity_counts[rarity] = rarity_counts.get(rarity, 0) + item["count"]
        
        return rarity_counts
    
    def get_category_counts(self) -> Dict[str, int]:
        """Get count of items per category in inventory."""
        items = self.get_inventory_items_with_details()
        category_counts = {}
        
        for item in items:
            category = item["category"]
            category_counts[category] = category_counts.get(category, 0) + item["count"]
        
        return category_counts
    
    def get_max_duplicate_count(self) -> Tuple[Optional[str], int]:
        """Get item with highest duplicate count."""
        items = self.get_inventory_items_with_details()
        if not items:
            return None, 0
        
        max_item = max(items, key=lambda x: x["count"])
        return max_item["id"], max_item["count"]
