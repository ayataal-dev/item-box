from typing import Dict, List, Optional, Tuple
from datetime import datetime, date
from save_manager import SaveManager
from box_system import BoxSystem
from inventory import Inventory
from collection import Collection
from shop import Shop


class AchievementSystem:
    """Manages achievement tracking and unlocking."""
    
    def __init__(self, save_manager: SaveManager, box_system: BoxSystem, 
                 inventory: Inventory, collection: Collection, shop: Shop):
        self.save_manager = save_manager
        self.box_system = box_system
        self.inventory = inventory
        self.collection = collection
        self.shop = shop
    
    def get_achievements(self) -> List[Dict]:
        """Get all achievement definitions."""
        data = self.save_manager.load_achievements()
        return data.get("achievements", [])
    
    def get_unlocked_achievements(self) -> List[str]:
        """Get list of unlocked achievement IDs."""
        player_data = self.save_manager.load_player_data()
        return player_data.get("achievements", [])
    
    def is_unlocked(self, achievement_id: str) -> bool:
        """Check if achievement is unlocked."""
        return achievement_id in self.get_unlocked_achievements()
    
    def unlock_achievement(self, achievement_id: str) -> Tuple[bool, int]:
        """
        Unlock an achievement.
        Returns (success, reward_coins).
        """
        if self.is_unlocked(achievement_id):
            return False, 0
        
        achievement = self._get_achievement_by_id(achievement_id)
        if not achievement:
            return False, 0
        
        player_data = self.save_manager.load_player_data()
        achievements = player_data.get("achievements", [])
        achievements.append(achievement_id)
        player_data["achievements"] = achievements
        
        # Update statistics
        stats = player_data.get("statistics", {})
        stats["achievements_unlocked"] = len(achievements)
        player_data["statistics"] = stats
        
        # Give reward
        reward = achievement.get("reward", 0)
        if reward > 0:
            self.shop.add_coins(reward)
        
        self.save_manager.save_player_data(player_data)
        return True, reward
    
    def _get_achievement_by_id(self, achievement_id: str) -> Optional[Dict]:
        """Get achievement definition by ID."""
        achievements = self.get_achievements()
        for achievement in achievements:
            if achievement["id"] == achievement_id:
                return achievement
        return None
    
    def check_all_achievements(self) -> List[Tuple[str, int]]:
        """
        Check all achievements and unlock any that are met.
        Returns list of (achievement_id, reward) for newly unlocked achievements.
        """
        newly_unlocked = []
        achievements = self.get_achievements()
        
        for achievement in achievements:
            if not self.is_unlocked(achievement["id"]):
                if self._check_achievement_condition(achievement):
                    success, reward = self.unlock_achievement(achievement["id"])
                    if success:
                        newly_unlocked.append((achievement["id"], reward))
        
        return newly_unlocked
    
    def _check_achievement_condition(self, achievement: Dict) -> bool:
        """Check if achievement condition is met."""
        condition = achievement.get("condition", {})
        condition_type = condition.get("type")
        
        player_data = self.save_manager.load_player_data()
        stats = player_data.get("statistics", {})
        
        if condition_type == "boxes_opened":
            return stats.get("total_boxes_opened", 0) >= condition.get("value", 0)
        
        elif condition_type == "rarity_obtained":
            rarity = condition.get("value")
            if isinstance(rarity, list):
                # Check if any of the rarities have been obtained
                rarity_counts = stats.get("rarity_counts", {})
                return any(rarity_counts.get(r, 0) > 0 for r in rarity)
            return stats.get("rarity_counts", {}).get(rarity, 0) > 0
        
        elif condition_type == "items_collected":
            return self.collection.get_collection_count() >= condition.get("value", 0)
        
        elif condition_type == "coin_balance":
            return self.shop.get_coin_balance() >= condition.get("value", 0)
        
        elif condition_type == "items_sold":
            return stats.get("items_sold", 0) >= condition.get("value", 0)
        
        elif condition_type == "daily_rarity":
            rarity = condition.get("rarity")
            count = condition.get("value", 0)
            daily_counts = stats.get("daily_rarity_counts", {})
            return daily_counts.get(rarity, 0) >= count
        
        elif condition_type == "collection_percentage":
            return self.collection.get_collection_percentage() >= condition.get("value", 0)
        
        elif condition_type == "rarity_complete":
            rarity = condition.get("value")
            return self.collection.is_rarity_complete(rarity)
        
        elif condition_type == "coins_spent":
            return stats.get("coin_spent", 0) >= condition.get("value", 0)
        
        elif condition_type == "coins_earned":
            return stats.get("total_coin_earned", 0) >= condition.get("value", 0)
        
        elif condition_type == "daily_streak":
            return stats.get("daily_streak", 0) >= condition.get("value", 0)
        
        elif condition_type == "play_time":
            return stats.get("play_time", 0) >= condition.get("value", 0)
        
        elif condition_type == "category_collected":
            category = condition.get("category")
            value = condition.get("value", 0)
            discovered = self.collection.get_discovered_items_by_category(category)
            return len(discovered) >= value
        
        elif condition_type == "specific_box_opened":
            box = condition.get("box")
            value = condition.get("value", 0)
            box_counts = stats.get("box_opened_counts", {})
            return box_counts.get(box, 0) >= value
        
        elif condition_type == "highest_value":
            return stats.get("highest_value_item", 0) >= condition.get("value", 0)
        
        elif condition_type == "max_duplicates":
            _, max_count = self.inventory.get_max_duplicate_count()
            return max_count >= condition.get("value", 0)
        
        elif condition_type == "rarity_sold":
            rarity = condition.get("rarity")
            value = condition.get("value", 0)
            # This would need tracking of sold items by rarity
            # For now, return False
            return False
        
        elif condition_type == "total_inventory":
            return self.inventory.get_total_items() >= condition.get("value", 0)
        
        elif condition_type == "box_types_opened":
            value = condition.get("value", 0)
            box_counts = stats.get("box_opened_counts", {})
            return len(box_counts) >= value
        
        elif condition_type == "achievements_unlocked":
            return len(self.get_unlocked_achievements()) >= condition.get("value", 0)
        
        elif condition_type == "rarity_from_box":
            # This would need tracking of which rarity came from which box
            return False
        
        elif condition_type == "unique_items":
            return self.inventory.get_unique_items_count() >= condition.get("value", 0)
        
        elif condition_type == "category_complete":
            category = condition.get("category")
            return self.collection.is_category_complete(category)
        
        elif condition_type == "first_box_opened":
            box = condition.get("box")
            box_counts = stats.get("box_opened_counts", {})
            return box_counts.get(box, 0) > 0
        
        elif condition_type == "duplicates_sold":
            # This would need tracking
            return False
        
        elif condition_type == "no_sell_streak":
            # This would need tracking
            return False
        
        elif condition_type == "total_inventory_value":
            return self.inventory.get_inventory_value() >= condition.get("value", 0)
        
        elif condition_type == "category_variety":
            value = condition.get("value", 0)
            category_counts = self.collection.get_category_completion()
            completed = len([c for c, data in category_counts.items() if data["discovered"] > 0])
            return completed >= value
        
        elif condition_type == "daily_rewards_claimed":
            return stats.get("daily_rewards_claimed", 0) >= condition.get("value", 0)
        
        elif condition_type == "high_value_sell":
            # This would need tracking
            return False
        
        elif condition_type == "total_sell_value":
            return stats.get("total_sell_value", 0) >= condition.get("value", 0)
        
        elif condition_type == "box_cost":
            # This would need tracking of most expensive box purchased
            return False
        
        elif condition_type == "lucky_streak":
            # This would need tracking
            return False
        
        elif condition_type == "unlucky_streak":
            # This would need tracking
            return False
        
        elif condition_type == "collection_speed":
            # This would need tracking
            return False
        
        elif condition_type == "efficiency_master":
            # Collection percentage > (boxes opened / total items) * 100
            collection_pct = self.collection.get_collection_percentage()
            boxes_opened = stats.get("total_boxes_opened", 0)
            total_items = self.box_system.get_total_items_count()
            if total_items == 0:
                return False
            expected_pct = (boxes_opened / total_items) * 100
            return collection_pct > expected_pct
        
        elif condition_type == "coin_flipper":
            # This would need tracking
            return False
        
        elif condition_type == "session_time":
            # This would need tracking
            return False
        
        elif condition_type == "time_based":
            # Check if current time meets condition
            current_hour = datetime.now().hour
            if "hour_before" in condition:
                return current_hour < condition["hour_before"]
            if "hour_after" in condition:
                return current_hour >= condition["hour_after"]
            return False
        
        elif condition_type == "weekend_boxes":
            # This would need tracking
            return False
        
        elif condition_type == "weekday_opened":
            # This would need tracking
            return False
        
        elif condition_type == "all_weekdays":
            # This would need tracking
            return False
        
        elif condition_type == "daily_boxes":
            return stats.get("daily_boxes_opened", 0) >= condition.get("value", 0)
        
        elif condition_type == "patient_collector":
            # This would need tracking
            return False
        
        elif condition_type == "impulse_buy":
            # This would need tracking
            return False
        
        elif condition_type == "minimalist":
            return self.inventory.get_total_items() == 0
        
        elif condition_type == "maximalist":
            # This would need tracking
            return False
        
        elif condition_type == "rarity_count":
            rarity = condition.get("rarity")
            value = condition.get("value", 0)
            rarity_counts = stats.get("rarity_counts", {})
            return rarity_counts.get(rarity, 0) >= value
        
        elif condition_type == "average_value":
            target_avg = condition.get("value", 0)
            items = self.inventory.get_inventory_items_with_details()
            if not items:
                return False
            total_value = sum(item["value"] for item in items)
            avg_value = total_value / len(items)
            return avg_value >= target_avg
        
        elif condition_type == "first_profit":
            # This would need tracking
            return False
        
        elif condition_type == "trade_total":
            # This would need tracking
            return False
        
        elif condition_type == "box_specialist":
            box = condition.get("box")
            percentage = condition.get("percentage", 0)
            count = condition.get("count", 0)
            
            box_counts = stats.get("box_opened_counts", {})
            total_boxes = stats.get("total_boxes_opened", 0)
            
            if "count" in condition:
                return box_counts.get(box, 0) >= count
            else:
                if total_boxes == 0:
                    return False
                box_pct = (box_counts.get(box, 0) / total_boxes) * 100
                return box_pct >= percentage
        
        elif condition_type == "true_completionist":
            return self.collection.get_collection_percentage() >= 100
        
        return False
    
    def track_box_opened(self, box_id: str, item: Dict):
        """Track box opening for achievement checking."""
        player_data = self.save_manager.load_player_data()
        stats = player_data.get("statistics", {})
        
        # Update box counts
        box_counts = stats.get("box_opened_counts", {})
        box_counts[box_id] = box_counts.get(box_id, 0) + 1
        stats["box_opened_counts"] = box_counts
        
        # Update rarity counts
        rarity = item["rarity"]
        rarity_counts = stats.get("rarity_counts", {})
        rarity_counts[rarity] = rarity_counts.get(rarity, 0) + 1
        stats["rarity_counts"] = rarity_counts
        
        # Update daily rarity counts
        daily_rarity_counts = stats.get("daily_rarity_counts", {})
        daily_rarity_counts[rarity] = daily_rarity_counts.get(rarity, 0) + 1
        stats["daily_rarity_counts"] = daily_rarity_counts
        
        # Update highest value item
        if item["value"] > stats.get("highest_value_item", 0):
            stats["highest_value_item"] = item["value"]
        
        # Update daily boxes opened
        stats["daily_boxes_opened"] = stats.get("daily_boxes_opened", 0) + 1
        
        player_data["statistics"] = stats
        self.save_manager.save_player_data(player_data)
    
    def track_item_sold(self, item: Dict, count: int):
        """Track item selling for achievement checking."""
        player_data = self.save_manager.load_player_data()
        stats = player_data.get("statistics", {})
        
        # Update items sold
        stats["items_sold"] = stats.get("items_sold", 0) + count
        
        player_data["statistics"] = stats
        self.save_manager.save_player_data(player_data)
    
    def update_play_time(self, seconds: int):
        """Update play time for achievement checking."""
        player_data = self.save_manager.load_player_data()
        stats = player_data.get("statistics", {})
        
        stats["play_time"] = stats.get("play_time", 0) + seconds
        
        player_data["statistics"] = stats
        self.save_manager.save_player_data(player_data)
    
    def reset_daily_stats(self):
        """Reset daily statistics (call at start of new day)."""
        player_data = self.save_manager.load_player_data()
        stats = player_data.get("statistics", {})
        
        stats["daily_boxes_opened"] = 0
        stats["daily_rarity_counts"] = {}
        
        player_data["statistics"] = stats
        self.save_manager.save_player_data(player_data)
    
    def get_achievement_progress(self, achievement_id: str) -> Dict[str, any]:
        """Get progress information for an achievement."""
        achievement = self._get_achievement_by_id(achievement_id)
        if not achievement:
            return {"unlocked": False, "progress": 0, "total": 0}
        
        if self.is_unlocked(achievement_id):
            return {"unlocked": True, "progress": 100, "total": 100}
        
        condition = achievement.get("condition", {})
        condition_type = condition.get("type")
        
        player_data = self.save_manager.load_player_data()
        stats = player_data.get("statistics", {})
        
        progress = 0
        total = condition.get("value", 1)
        
        if condition_type == "boxes_opened":
            progress = stats.get("total_boxes_opened", 0)
        
        elif condition_type == "items_collected":
            progress = self.collection.get_collection_count()
        
        elif condition_type == "coin_balance":
            progress = self.shop.get_coin_balance()
        
        elif condition_type == "items_sold":
            progress = stats.get("items_sold", 0)
        
        elif condition_type == "coins_spent":
            progress = stats.get("coin_spent", 0)
        
        elif condition_type == "coins_earned":
            progress = stats.get("total_coin_earned", 0)
        
        elif condition_type == "daily_streak":
            progress = stats.get("daily_streak", 0)
        
        elif condition_type == "play_time":
            progress = stats.get("play_time", 0)
        
        elif condition_type == "achievements_unlocked":
            progress = len(self.get_unlocked_achievements())
        
        elif condition_type == "total_inventory":
            progress = self.inventory.get_total_items()
        
        elif condition_type == "box_types_opened":
            box_counts = stats.get("box_opened_counts", {})
            progress = len(box_counts)
        
        elif condition_type == "unique_items":
            progress = self.inventory.get_unique_items_count()
        
        elif condition_type == "collection_percentage":
            progress = int(self.collection.get_collection_percentage())
            total = 100
        
        return {
            "unlocked": False,
            "progress": min(progress, total),
            "total": total
        }
    
    def get_achievements_summary(self) -> Dict[str, any]:
        """Get overall achievements summary."""
        all_achievements = self.get_achievements()
        unlocked = self.get_unlocked_achievements()
        
        return {
            "total": len(all_achievements),
            "unlocked": len(unlocked),
            "locked": len(all_achievements) - len(unlocked),
            "percentage": (len(unlocked) / len(all_achievements) * 100) if all_achievements else 0
        }
