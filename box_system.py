import random
from typing import Dict, List, Optional, Tuple
from save_manager import SaveManager


class BoxSystem:
    """Handles box opening logic and rarity calculation."""
    
    def __init__(self, save_manager: SaveManager):
        self.save_manager = save_manager
        self._boxes_data = None
        self._items_data = None
        self._rarities_data = None
    
    def _load_boxes(self) -> List[Dict]:
        """Load boxes data from save manager."""
        if self._boxes_data is None:
            data = self.save_manager.load_boxes()
            self._boxes_data = data.get("boxes", [])
        return self._boxes_data
    
    def _load_items(self) -> List[Dict]:
        """Load items data from save manager."""
        if self._items_data is None:
            data = self.save_manager.load_items()
            self._items_data = data.get("items", [])
        return self._items_data
    
    def _load_rarities(self) -> List[Dict]:
        """Load rarities data from save manager."""
        if self._rarities_data is None:
            data = self.save_manager.load_rarities()
            self._rarities_data = data.get("rarities", [])
        return self._rarities_data
    
    def get_box_by_id(self, box_id: str) -> Optional[Dict]:
        """Get box configuration by ID."""
        boxes = self._load_boxes()
        for box in boxes:
            if box["id"] == box_id:
                return box
        return None
    
    def get_all_boxes(self) -> List[Dict]:
        """Get all available boxes."""
        return self._load_boxes()
    
    def get_rarity_by_name(self, rarity_name: str) -> Optional[Dict]:
        """Get rarity configuration by name."""
        rarities = self._load_rarities()
        for rarity in rarities:
            if rarity["name"] == rarity_name:
                return rarity
        return None
    
    def get_all_rarities(self) -> List[Dict]:
        """Get all rarity configurations."""
        return self._load_rarities()
    
    def get_item_by_id(self, item_id: str) -> Optional[Dict]:
        """Get item by ID."""
        items = self._load_items()
        for item in items:
            if item["id"] == item_id:
                return item
        return None
    
    def get_items_by_category(self, category: str) -> List[Dict]:
        """Get all items in a category."""
        items = self._load_items()
        return [item for item in items if item["category"] == category]
    
    def get_items_by_rarity(self, rarity: str) -> List[Dict]:
        """Get all items of a specific rarity."""
        items = self._load_items()
        return [item for item in items if item["rarity"] == rarity]
    
    def open_box(self, box_id: str) -> Optional[Dict]:
        """
        Open a box and return a random item.
        Returns None if box doesn't exist or no eligible items.
        """
        box = self.get_box_by_id(box_id)
        if not box:
            return None
        
        # Get items that can appear in this box
        eligible_items = self._get_eligible_items(box)
        if not eligible_items:
            return None
        
        # Determine rarity based on box weights
        rarity = self._determine_rarity(box, {item["rarity"] for item in eligible_items})

        if rarity is None:
            return random.choice(eligible_items)
        
        # Filter items by determined rarity
        rarity_items = [item for item in eligible_items if item["rarity"] == rarity]
        
        # Select random item
        selected_item = random.choice(rarity_items)
        
        return selected_item
    
    def _get_eligible_items(self, box: Dict) -> List[Dict]:
        """Get items that can appear in this box."""
        items = self._load_items()
        allowed_categories = box.get("allowed_categories", [])
        
        eligible = []
        for item in items:
            # Check if item's category is allowed
            if item["category"] in allowed_categories:
                eligible.append(item)
        
        return eligible
    
    def _determine_rarity(self, box: Dict, eligible_rarities: set[str]) -> Optional[str]:
        """Choose only rarities that can actually produce an item."""
        rarity_weights = {
            rarity: weight for rarity, weight in box.get("rarity_weights", {}).items()
            if rarity in eligible_rarities and weight > 0
        }

        if not rarity_weights:
            return None

        # Convert weights to lists for random.choices
        rarities = list(rarity_weights.keys())
        weights = list(rarity_weights.values())
        
        # Select rarity based on weights
        selected_rarity = random.choices(rarities, weights=weights, k=1)[0]
        return selected_rarity
    
    def open_multiple_boxes(self, box_id: str, count: int) -> List[Dict]:
        """Open multiple boxes and return list of items."""
        items = []
        for _ in range(count):
            item = self.open_box(box_id)
            if item:
                items.append(item)
        return items
    
    def get_box_price(self, box_id: str) -> int:
        """Get the price of a box."""
        box = self.get_box_by_id(box_id)
        if box:
            return box.get("price", 0)
        return 0
    
    def get_rarity_color(self, rarity_name: str) -> str:
        """Get the color for a rarity."""
        rarity = self.get_rarity_by_name(rarity_name)
        if rarity:
            return rarity.get("color", "#808080")
        return "#808080"
    
    def get_rarity_icon(self, rarity_name: str) -> str:
        """Get the icon for a rarity."""
        rarity = self.get_rarity_by_name(rarity_name)
        if rarity:
            return rarity.get("icon", "⚪")
        return "⚪"
    
    def get_rarity_animation_speed(self, rarity_name: str) -> str:
        """Get the animation speed for a rarity."""
        rarity = self.get_rarity_by_name(rarity_name)
        if rarity:
            return rarity.get("animation_speed", "fast")
        return "fast"
    
    def get_rarity_particle_count(self, rarity_name: str) -> int:
        """Get the particle count for a rarity."""
        rarity = self.get_rarity_by_name(rarity_name)
        if rarity:
            return rarity.get("particle_count", 5)
        return 5
    
    def get_total_items_count(self) -> int:
        """Get total number of items in database."""
        items = self._load_items()
        return len(items)
    
    def get_items_by_rarity_count(self, rarity: str) -> int:
        """Get count of items with specific rarity."""
        items = self._load_items()
        return sum(1 for item in items if item["rarity"] == rarity)
    
    def get_categories(self) -> List[str]:
        """Get all unique categories."""
        items = self._load_items()
        categories = set(item["category"] for item in items)
        return sorted(list(categories))
    
    def reload_data(self):
        """Reload data from save manager."""
        self._boxes_data = None
        self._items_data = None
        self._rarities_data = None
