from typing import Dict, List, Optional, Tuple
from save_manager import SaveManager
from box_system import BoxSystem


class Shop:
    """Manages the shop system for purchasing boxes."""
    
    def __init__(self, save_manager: SaveManager, box_system: BoxSystem):
        self.save_manager = save_manager
        self.box_system = box_system
    
    def get_coin_balance(self) -> int:
        """Get player's current coin balance."""
        player_data = self.save_manager.load_player_data()
        return player_data.get("coin", 0)
    
    def add_coins(self, amount: int) -> bool:
        """Add coins to player balance."""
        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            return False
        player_data = self.save_manager.load_player_data()
        player_data["coin"] = player_data.get("coin", 0) + amount
        
        # Update statistics
        stats = player_data.get("statistics", {})
        stats["total_coin_earned"] = stats.get("total_coin_earned", 0) + amount
        player_data["statistics"] = stats
        
        return self.save_manager.save_player_data(player_data)
    
    def remove_coins(self, amount: int) -> bool:
        """Remove coins from player balance."""
        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            return False
        player_data = self.save_manager.load_player_data()
        current_balance = player_data.get("coin", 0)
        
        if current_balance < amount:
            return False
        
        player_data["coin"] = current_balance - amount
        
        # Update statistics
        stats = player_data.get("statistics", {})
        stats["coin_spent"] = stats.get("coin_spent", 0) + amount
        player_data["statistics"] = stats
        
        return self.save_manager.save_player_data(player_data)
    
    def purchase_box(self, box_id: str, quantity: int = 1) -> Tuple[bool, str]:
        """
        Purchase box(es).
        Returns (success, message).
        """
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            return False, "Quantity must be a positive integer"
        box = self.box_system.get_box_by_id(box_id)
        if not box:
            return False, "Box not found"
        
        total_cost = box["price"] * quantity
        current_balance = self.get_coin_balance()
        
        if current_balance < total_cost:
            return False, f"Insufficient coins. Need {total_cost}, have {current_balance}"
        
        if self.remove_coins(total_cost):
            return True, f"Successfully purchased {quantity} {box['name']}(s) for {total_cost} coins"
        
        return False, "Failed to process purchase"
    
    def get_available_boxes(self) -> List[Dict]:
        """Get all available boxes with purchase info."""
        boxes = self.box_system.get_all_boxes()
        current_balance = self.get_coin_balance()
        
        boxes_with_info = []
        for box in boxes:
            box_copy = box.copy()
            box_copy["can_afford"] = current_balance >= box["price"]
            boxes_with_info.append(box_copy)
        
        return boxes_with_info
    
    def get_box_by_id(self, box_id: str) -> Optional[Dict]:
        """Get box information."""
        return self.box_system.get_box_by_id(box_id)
    
    def can_afford_box(self, box_id: str, quantity: int = 1) -> bool:
        """Check if player can afford box(es)."""
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            return False
        box = self.box_system.get_box_by_id(box_id)
        if not box:
            return False
        
        total_cost = box["price"] * quantity
        return self.get_coin_balance() >= total_cost
    
    def get_purchase_history(self) -> Dict[str, int]:
        """Get statistics about box purchases."""
        player_data = self.save_manager.load_player_data()
        stats = player_data.get("statistics", {})
        return stats.get("box_opened_counts", {})
    
    def get_most_purchased_box(self) -> Optional[str]:
        """Get the most purchased box type."""
        history = self.get_purchase_history()
        if not history:
            return None
        
        return max(history, key=history.get)
    
    def get_total_spent(self) -> int:
        """Get total coins spent on boxes."""
        player_data = self.save_manager.load_player_data()
        stats = player_data.get("statistics", {})
        return stats.get("coin_spent", 0)
    
    def get_total_earned(self) -> int:
        """Get total coins earned."""
        player_data = self.save_manager.load_player_data()
        stats = player_data.get("statistics", {})
        return stats.get("total_coin_earned", 0)
    
    def claim_daily_reward(self) -> Tuple[bool, int, str]:
        """
        Claim daily reward.
        Returns (success, reward_amount, message).
        """
        from copy import deepcopy
        from datetime import date
        
        player_data = deepcopy(self.save_manager.load_player_data())
        daily_reward = player_data.get("daily_reward", {})
        stats = player_data.get("statistics", {})
        
        last_claimed = daily_reward.get("last_claimed")
        streak = daily_reward.get("streak", 0)
        
        today = date.today().isoformat()
        
        if last_claimed == today:
            return False, 0, "Daily reward already claimed today"
        
        # Calculate streak
        if last_claimed:
            last_date = date.fromisoformat(last_claimed)
            if (date.today() - last_date).days == 1:
                streak += 1
            else:
                streak = 1
        else:
            streak = 1
        
        # Calculate reward based on streak
        base_reward = 100
        streak_bonus = min(streak * 50, 500)  # Max 500 bonus
        total_reward = base_reward + streak_bonus
        
        # Save the coin grant and claim marker together.
        player_data["coin"] = player_data.get("coin", 0) + total_reward
        stats["total_coin_earned"] = stats.get("total_coin_earned", 0) + total_reward
        
        # Update daily reward info
        daily_reward["last_claimed"] = today
        daily_reward["streak"] = streak
        player_data["daily_reward"] = daily_reward
        
        # Update statistics
        stats["daily_rewards_claimed"] = stats.get("daily_rewards_claimed", 0) + 1
        stats["daily_streak"] = streak
        player_data["statistics"] = stats
        
        if not self.save_manager.save_player_data(player_data):
            return False, 0, "Failed to save daily reward"
        
        return True, total_reward, f"Claimed daily reward: {total_reward} coins (Streak: {streak})"
    
    def get_daily_reward_info(self) -> Dict[str, any]:
        """Get daily reward information."""
        from datetime import date
        
        player_data = self.save_manager.load_player_data()
        daily_reward = player_data.get("daily_reward", {})
        
        last_claimed = daily_reward.get("last_claimed")
        streak = daily_reward.get("streak", 0)
        
        today = date.today().isoformat()
        can_claim = last_claimed != today
        
        # Calculate next reward
        base_reward = 100
        try:
            days_since_claim = (date.today() - date.fromisoformat(last_claimed)).days if last_claimed else None
        except ValueError:
            days_since_claim = None
        next_streak = streak + 1 if days_since_claim in (0, 1) else 1
        streak_bonus = min(next_streak * 50, 500)
        next_reward = base_reward + streak_bonus
        
        return {
            "can_claim": can_claim,
            "streak": streak,
            "last_claimed": last_claimed,
            "next_reward": next_reward
        }
    
    def give_gift(self, amount: int = 100) -> bool:
        """Give gift coins (for events, achievements, etc.)."""
        return self.add_coins(amount)
    
    def get_shop_summary(self) -> Dict[str, any]:
        """Get overall shop summary."""
        return {
            "coin_balance": self.get_coin_balance(),
            "total_spent": self.get_total_spent(),
            "total_earned": self.get_total_earned(),
            "available_boxes": len(self.get_available_boxes()),
            "daily_reward": self.get_daily_reward_info()
        }
