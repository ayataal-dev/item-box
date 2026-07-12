import customtkinter as ctk
from tkinter import ttk, messagebox
from typing import Optional, Dict, List
import threading


class GameUI:
    """Main UI class for Random Box Simulator."""
    
    def __init__(self, app):
        self.app = app
        self.root = app.root
        
        # Current tab
        self.current_tab = "box"
        
        # Animation state
        self.is_animating = False
        self.animation_callback = None
        
        # Create main UI
        self.create_main_ui()
    
    def show(self):
        """Show the main UI."""
        self.main_frame.pack(fill="both", expand=True)
    
    def create_main_ui(self):
        """Create the main UI structure."""
        # Main container
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header with coin display
        self.create_header()
        
        # Tab navigation
        self.create_tab_navigation()
        
        # Content area
        self.content_frame = ctk.CTkFrame(self.main_frame)
        self.content_frame.pack(fill="both", expand=True, pady=(10, 0))
        
        # Create all tab contents
        self.create_box_tab()
        self.create_inventory_tab()
        self.create_collection_tab()
        self.create_shop_tab()
        self.create_achievements_tab()
        self.create_stats_tab()
        
        # Show default tab
        self.show_tab("box")
    
    def create_header(self):
        """Create the header with coin display."""
        self.header = ctk.CTkFrame(self.main_frame, height=70, fg_color="#1e1e2e", corner_radius=15)
        self.header.pack(fill="x", pady=(0, 10))
        self.header.pack_propagate(False)
        
        # Title
        title_label = ctk.CTkLabel(
            self.header, 
            text="🎁 Random Box Simulator", 
            font=("Segoe UI", 26, "bold"),
            text_color="#ffffff"
        )
        title_label.pack(side="left", padx=25, pady=15)
        
        # Coin display with gradient effect
        coin_frame = ctk.CTkFrame(self.header, fg_color="#2d2d44", corner_radius=10)
        coin_frame.pack(side="right", padx=15, pady=12)
        
        self.coin_label = ctk.CTkLabel(
            coin_frame,
            text=f"💰 {self.app.shop.get_coin_balance():,}",
            font=("Segoe UI", 18, "bold"),
            text_color="#FFD700",
            padx=15,
            pady=8
        )
        self.coin_label.pack()
        
        # Daily reward button
        daily_btn = ctk.CTkButton(
            self.header,
            text="🎁 Daily Reward",
            command=self.claim_daily_reward,
            width=160,
            height=40,
            fg_color="#6366f1",
            hover_color="#818cf8",
            font=("Segoe UI", 12, "bold"),
            corner_radius=10
        )
        daily_btn.pack(side="right", padx=(0, 10), pady=15)
    
    def create_tab_navigation(self):
        """Create the tab navigation buttons."""
        self.tab_frame = ctk.CTkFrame(self.main_frame, height=60, fg_color="#252538", corner_radius=12)
        self.tab_frame.pack(fill="x", pady=(0, 10))
        self.tab_frame.pack_propagate(False)
        
        tabs = [
            ("📦 Box Opening", "box"),
            ("🎒 Inventory", "inventory"),
            ("📖 Collection", "collection"),
            ("🛒 Shop", "shop"),
            ("🏆 Achievements", "achievements"),
            ("📊 Statistics", "stats")
        ]
        
        self.tab_buttons = {}
        for text, tab_id in tabs:
            btn = ctk.CTkButton(
                self.tab_frame,
                text=text,
                command=lambda t=tab_id: self.show_tab(t),
                width=160,
                height=45,
                fg_color="transparent",
                hover_color="#3d3d5c",
                text_color="#a0a0b0",
                font=("Segoe UI", 11, "bold"),
                corner_radius=8
            )
            btn.pack(side="left", padx=5, pady=8)
            self.tab_buttons[tab_id] = btn
    
    def show_tab(self, tab_id: str):
        """Show the specified tab."""
        # Hide all tab contents
        for tab in ["box", "inventory", "collection", "shop", "achievements", "stats"]:
            if hasattr(self, f"{tab}_content"):
                getattr(self, f"{tab}_content").pack_forget()
        
        # Reset tab button styles
        for btn_id, btn in self.tab_buttons.items():
            btn.configure(fg_color="transparent", text_color="#a0a0b0")
        
        # Show selected tab
        if hasattr(self, f"{tab_id}_content"):
            getattr(self, f"{tab_id}_content").pack(fill="both", expand=True)
        
        # Highlight selected button
        self.tab_buttons[tab_id].configure(fg_color="#6366f1", text_color="#ffffff")
        
        self.current_tab = tab_id
        
        # Refresh content
        self.refresh_tab_content(tab_id)
    
    def refresh_tab_content(self, tab_id: str):
        """Refresh the content of the specified tab."""
        if tab_id == "box":
            self.refresh_box_tab()
        elif tab_id == "inventory":
            self.refresh_inventory_tab()
        elif tab_id == "collection":
            self.refresh_collection_tab()
        elif tab_id == "shop":
            self.refresh_shop_tab()
        elif tab_id == "achievements":
            self.refresh_achievements_tab()
        elif tab_id == "stats":
            self.refresh_stats_tab()
        
        # Update coin display
        self.coin_label.configure(text=f"💰 {self.app.shop.get_coin_balance():,}")
    
    def create_box_tab(self):
        """Create the box opening tab."""
        self.box_content = ctk.CTkFrame(self.content_frame, fg_color="#1a1a2e")
        
        # Left panel - box selection
        left_panel = ctk.CTkFrame(self.box_content, width=320, fg_color="#252538", corner_radius=15)
        left_panel.pack(side="left", fill="y", padx=(10, 10), pady=10)
        left_panel.pack_propagate(False)
        
        ctk.CTkLabel(left_panel, text="📦 Select Box", font=("Segoe UI", 18, "bold"), 
                    text_color="#ffffff").pack(pady=(15, 10))
        
        # Box list (scrollable frame with buttons)
        self.box_scroll = ctk.CTkScrollableFrame(left_panel, width=300, height=450, 
                                                 fg_color="transparent")
        self.box_scroll.pack(padx=10, pady=10)
        
        self.selected_box = None
        self.box_buttons = {}
        
        # Open button
        self.open_btn = ctk.CTkButton(
            left_panel,
            text="🎁 Open Box",
            command=self.open_box,
            height=55,
            font=("Segoe UI", 14, "bold"),
            fg_color="#10b981",
            hover_color="#059669",
            corner_radius=12
        )
        self.open_btn.pack(padx=10, pady=10, fill="x")
        
        # Open multiple button
        self.open_multiple_btn = ctk.CTkButton(
            left_panel,
            text="🎁 Open 10 Boxes",
            command=lambda: self.open_multiple_boxes(10),
            height=45,
            fg_color="#6366f1",
            hover_color="#4f46e5",
            corner_radius=12
        )
        self.open_multiple_btn.pack(padx=10, pady=(0, 15), fill="x")
        
        # Right panel - result display
        right_panel = ctk.CTkFrame(self.box_content, fg_color="#252538", corner_radius=15)
        right_panel.pack(side="right", fill="both", expand=True, padx=(10, 10), pady=10)
        
        ctk.CTkLabel(right_panel, text="✨ Result", font=("Segoe UI", 18, "bold"), 
                    text_color="#ffffff").pack(pady=(15, 10))
        
        # Result display
        self.result_frame = ctk.CTkFrame(right_panel, fg_color="#1a1a2e", corner_radius=12)
        self.result_frame.pack(fill="both", expand=True, padx=10, pady=(0, 15))
        
        # Placeholder
        self.result_label = ctk.CTkLabel(
            self.result_frame,
            text="🎯 Select a box and click Open",
            font=("Segoe UI", 16),
            text_color="#666"
        )
        self.result_label.pack(expand=True)
    
    def refresh_box_tab(self):
        """Refresh the box tab content."""
        # Clear existing buttons
        for widget in self.box_scroll.winfo_children():
            widget.destroy()
        
        boxes = self.app.box_system.get_all_boxes()
        
        for box in boxes:
            price = box["price"]
            can_afford = self.app.shop.get_coin_balance() >= price
            status = "✓" if can_afford else "✗"
            
            # Create button for each box
            btn = ctk.CTkButton(
                self.box_scroll,
                text=f"{status} {box['name']}\n💰 {price:,}",
                command=lambda b=box: self.select_box(b),
                height=55,
                fg_color="#3d3d5c" if can_afford else "#2d2d44",
                hover_color="#4d4d6c" if can_afford else "#3d3d54",
                text_color="#ffffff",
                font=("Segoe UI", 11, "bold"),
                corner_radius=10
            )
            btn.pack(fill="x", pady=3)
            self.box_buttons[box["id"]] = btn
    
    def select_box(self, box: dict):
        """Select a box."""
        self.selected_box = box
        
        # Update button styles
        for box_id, btn in self.box_buttons.items():
            if box_id == box["id"]:
                btn.configure(fg_color="#1f6aa5")
            else:
                price = self.app.box_system.get_box_by_id(box_id)["price"]
                can_afford = self.app.shop.get_coin_balance() >= price
                btn.configure(fg_color="gray30" if can_afford else "gray20")
    
    def open_box(self):
        """Open a single box."""
        if self.is_animating:
            return
        
        # Get selected box
        if not self.selected_box:
            messagebox.showwarning("Warning", "Please select a box first")
            return
        
        box = self.selected_box
        
        # Check if can afford
        if not self.app.shop.can_afford_box(box["id"]):
            messagebox.showwarning("Warning", "Not enough coins")
            return
        
        # Purchase and open
        success, msg = self.app.shop.purchase_box(box["id"])
        if not success:
            messagebox.showerror("Error", msg)
            return
        
        # Get item
        item = self.app.box_system.open_box(box["id"])
        if not item:
            messagebox.showerror("Error", "Failed to open box")
            return
        
        # Add to inventory and collection
        self.app.inventory.add_item(item["id"])
        self.app.collection.add_to_collection(item["id"])
        
        # Track for achievements
        self.app.achievements.track_box_opened(box["id"], item)
        
        # Display result
        self.display_item_result(item)
        
        # Check achievements
        newly_unlocked = self.app.achievements.check_all_achievements()
        if newly_unlocked:
            achievement_names = [self.app.achievements._get_achievement_by_id(aid)["name"] 
                               for aid, _ in newly_unlocked]
            messagebox.showinfo("Achievement Unlocked!", 
                              f"\n".join(achievement_names))
        
        # Refresh UI
        self.refresh_tab_content("box")
    
    def open_multiple_boxes(self, count: int):
        """Open multiple boxes."""
        if self.is_animating:
            return
        
        # Get selected box
        if not self.selected_box:
            messagebox.showwarning("Warning", "Please select a box first")
            return
        
        box = self.selected_box
        
        # Check if can afford
        total_cost = box["price"] * count
        if not self.app.shop.can_afford_box(box["id"], count):
            messagebox.showwarning("Warning", f"Not enough coins. Need {total_cost:,}")
            return
        
        # Purchase
        success, msg = self.app.shop.purchase_box(box["id"], count)
        if not success:
            messagebox.showerror("Error", msg)
            return
        
        # Open boxes
        items = self.app.box_system.open_multiple_boxes(box["id"], count)
        
        # Add to inventory and collection
        for item in items:
            self.app.inventory.add_item(item["id"])
            self.app.collection.add_to_collection(item["id"])
            self.app.achievements.track_box_opened(box["id"], item)
        
        # Display results
        self.display_multiple_results(items)
        
        # Check achievements
        newly_unlocked = self.app.achievements.check_all_achievements()
        if newly_unlocked:
            achievement_names = [self.app.achievements._get_achievement_by_id(aid)["name"] 
                               for aid, _ in newly_unlocked]
            messagebox.showinfo("Achievement Unlocked!", 
                              f"\n".join(achievement_names))
        
        # Refresh UI
        self.refresh_tab_content("box")
    
    def get_category_emoji(self, category: str) -> str:
        """Get emoji for item category."""
        emoji_map = {
            "Food": "🍔",
            "Animals": "🐾",
            "Fantasy": "🧙",
            "Magic": "✨",
            "Space": "🚀",
            "Technology": "🤖",
            "Weapons": "⚔️",
            "Plants": "🌿",
            "Monsters": "👹",
            "Robots": "🦾",
            "Memes": "😂",
            "Ancient Relics": "🏺",
            "Vehicles": "🚗",
            "Sports": "⚽",
            "Music": "🎵",
            "Internet": "🌐",
            "Nature": "🌲",
            "Pets": "🐕",
            "Ocean": "🐠",
            "Dinosaurs": "🦖",
            "Dragon": "🐉",
            "Mythology": "⚡",
            "Aliens": "👽",
            "Treasure": "💎",
            "Pirates": "🏴‍☠️",
            "Kingdom": "👑",
            "Random Objects": "📦",
            "Funny Objects": "🤪",
            "Impossible Objects": "🌀",
            "Cosmic Objects": "🌌"
        }
        return emoji_map.get(category, "📦")
    
    def display_item_result(self, item: Dict):
        """Display a single item result."""
        self.result_label.pack_forget()
        
        # Clear result frame
        for widget in self.result_frame.winfo_children():
            widget.destroy()
        
        # Get rarity info
        rarity = item["rarity"]
        color = self.app.box_system.get_rarity_color(rarity)
        rarity_icon = self.app.box_system.get_rarity_icon(rarity)
        category_emoji = self.get_category_emoji(item["category"])
        
        # Create result display with gradient effect
        result_container = ctk.CTkFrame(self.result_frame, fg_color=color, corner_radius=20)
        result_container.pack(expand=True, fill="both", padx=30, pady=30)
        
        # Inner frame for better visual
        inner_frame = ctk.CTkFrame(result_container, fg_color="transparent")
        inner_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        # Category emoji (large)
        emoji_label = ctk.CTkLabel(
            inner_frame,
            text=category_emoji,
            font=("Segoe UI Emoji", 80)
        )
        emoji_label.pack(pady=(30, 10))
        
        # Rarity icon
        rarity_icon_label = ctk.CTkLabel(
            inner_frame,
            text=rarity_icon,
            font=("Segoe UI Emoji", 40)
        )
        rarity_icon_label.pack(pady=5)
        
        # Rarity
        rarity_label = ctk.CTkLabel(
            inner_frame,
            text=rarity.upper(),
            font=("Arial", 28, "bold"),
            text_color="white"
        )
        rarity_label.pack(pady=5)
        
        # Item name
        name_label = ctk.CTkLabel(
            inner_frame,
            text=item["name"],
            font=("Arial", 22, "bold"),
            text_color="white",
            wraplength=400
        )
        name_label.pack(pady=10)
        
        # Value with coin icon
        value_label = ctk.CTkLabel(
            inner_frame,
            text=f"💰 {item['value']:,}",
            font=("Arial", 18, "bold"),
            text_color="#FFD700"
        )
        value_label.pack(pady=5)
        
        # Category
        category_label = ctk.CTkLabel(
            inner_frame,
            text=f"📁 {item['category']}",
            font=("Arial", 14),
            text_color="white"
        )
        category_label.pack(pady=5)
        
        # Sell price
        sell_label = ctk.CTkLabel(
            inner_frame,
            text=f"💵 Sell: {item['sell_price']:,}",
            font=("Arial", 12),
            text_color="#90EE90"
        )
        sell_label.pack(pady=(10, 0))
    
    def display_multiple_results(self, items: List[Dict]):
        """Display multiple item results."""
        self.result_label.pack_forget()
        
        # Clear result frame
        for widget in self.result_frame.winfo_children():
            widget.destroy()
        
        # Create scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(self.result_frame)
        scroll_frame.pack(fill="both", expand=True)
        
        # Display each item
        for item in items:
            rarity = item["rarity"]
            color = self.app.box_system.get_rarity_color(rarity)
            rarity_icon = self.app.box_system.get_rarity_icon(rarity)
            category_emoji = self.get_category_emoji(item["category"])
            
            item_frame = ctk.CTkFrame(scroll_frame, fg_color=color, corner_radius=10)
            item_frame.pack(fill="x", padx=5, pady=3)
            
            ctk.CTkLabel(item_frame, text=category_emoji, font=("Segoe UI Emoji", 28)).pack(side="left", padx=10)
            ctk.CTkLabel(item_frame, text=rarity_icon, font=("Segoe UI Emoji", 20)).pack(side="left", padx=5)
            ctk.CTkLabel(item_frame, text=item["name"], font=("Arial", 13, "bold"), 
                        text_color="white").pack(side="left", padx=10)
            ctk.CTkLabel(item_frame, text=f"💰{item['value']:,}", font=("Arial", 11), 
                        text_color="#FFD700").pack(side="right", padx=10)
    
    def create_inventory_tab(self):
        """Create the inventory tab."""
        self.inventory_content = ctk.CTkFrame(self.content_frame)
        
        # Top bar with search and filters
        top_bar = ctk.CTkFrame(self.inventory_content, height=60)
        top_bar.pack(fill="x", padx=10, pady=10)
        top_bar.pack_propagate(False)
        
        # Search
        ctk.CTkLabel(top_bar, text="Search:").pack(side="left", padx=5)
        self.search_entry = ctk.CTkEntry(top_bar, width=200)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", self.filter_inventory)
        
        # Rarity filter
        ctk.CTkLabel(top_bar, text="Rarity:").pack(side="left", padx=5)
        self.rarity_filter = ctk.CTkOptionMenu(
            top_bar,
            values=["All", "Common", "Uncommon", "Rare", "Epic", "Legendary", 
                   "Mythic", "Ancient", "Divine", "Celestial", "Secret"],
            command=self.filter_inventory
        )
        self.rarity_filter.pack(side="left", padx=5)
        
        # Sort
        ctk.CTkLabel(top_bar, text="Sort:").pack(side="left", padx=5)
        self.sort_filter = ctk.CTkOptionMenu(
            top_bar,
            values=["Name", "Value", "Rarity"],
            command=self.filter_inventory
        )
        self.sort_filter.pack(side="left", padx=5)
        
        # Sell buttons
        sell_frame = ctk.CTkFrame(top_bar)
        sell_frame.pack(side="right", padx=10)
        
        ctk.CTkButton(sell_frame, text="Sell Duplicates", 
                     command=self.sell_duplicates, width=120).pack(side="left", padx=2)
        ctk.CTkButton(sell_frame, text="Sell All Common", 
                     command=lambda: self.sell_by_rarity("Common"), width=120).pack(side="left", padx=2)
        
        # Inventory display
        self.inventory_scroll = ctk.CTkScrollableFrame(self.inventory_content)
        self.inventory_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    
    def refresh_inventory_tab(self):
        """Refresh the inventory tab."""
        # Clear inventory display
        for widget in self.inventory_scroll.winfo_children():
            widget.destroy()
        
        # Get inventory items
        items = self.app.inventory.get_inventory_items_with_details()
        
        # Apply filters
        search_query = self.search_entry.get().lower()
        rarity_filter = self.rarity_filter.get()
        sort_filter = self.sort_filter.get()
        
        # Filter by search
        if search_query:
            items = [item for item in items if search_query in item["name"].lower()]
        
        # Filter by rarity
        if rarity_filter != "All":
            items = [item for item in items if item["rarity"] == rarity_filter]
        
        # Sort
        if sort_filter == "Name":
            items.sort(key=lambda x: x["name"].lower())
        elif sort_filter == "Value":
            items.sort(key=lambda x: x["value"], reverse=True)
        elif sort_filter == "Rarity":
            rarity_order = {"Common": 0, "Uncommon": 1, "Rare": 2, "Epic": 3,
                          "Legendary": 4, "Mythic": 5, "Ancient": 6, "Divine": 7,
                          "Celestial": 8, "Secret": 9}
            items.sort(key=lambda x: rarity_order.get(x["rarity"], 0))
        
        # Display items
        for item in items:
            self.create_inventory_item(item)
        
        # Show total count
        count_label = ctk.CTkLabel(
            self.inventory_scroll,
            text=f"Total Items: {self.app.inventory.get_total_items()} | Unique: {len(items)}",
            font=("Arial", 12, "bold")
        )
        count_label.pack(pady=10)
    
    def create_inventory_item(self, item: Dict):
        """Create a single inventory item display."""
        rarity = item["rarity"]
        color = self.app.box_system.get_rarity_color(rarity)
        rarity_icon = self.app.box_system.get_rarity_icon(rarity)
        category_emoji = self.get_category_emoji(item["category"])
        
        item_frame = ctk.CTkFrame(
            self.inventory_scroll,
            fg_color=color,
            height=70,
            corner_radius=12
        )
        item_frame.pack(fill="x", padx=5, pady=3)
        item_frame.pack_propagate(False)
        
        # Category emoji
        ctk.CTkLabel(item_frame, text=category_emoji, font=("Segoe UI Emoji", 32)).pack(side="left", padx=12)
        
        # Rarity icon
        ctk.CTkLabel(item_frame, text=rarity_icon, font=("Segoe UI Emoji", 24)).pack(side="left", padx=5)
        
        # Info
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.pack(side="left", padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(info_frame, text=item["name"], font=("Arial", 13, "bold"),
                    text_color="white").pack(anchor="w")
        ctk.CTkLabel(info_frame, text=f"{rarity} • {item['category']}", 
                    font=("Arial", 11), text_color="white").pack(anchor="w")
        ctk.CTkLabel(info_frame, text=f"💰{item['value']:,} • x{item['count']}", 
                    font=("Arial", 10), text_color="#FFD700").pack(anchor="w")
        
        # Sell button
        sell_btn = ctk.CTkButton(
            item_frame,
            text=f"💵{item['sell_price']:,}",
            command=lambda i=item: self.sell_item(i["id"], 1),
            width=90,
            height=35,
            fg_color="#2d5a3d",
            hover_color="#3d7a4d"
        )
        sell_btn.pack(side="right", padx=10, pady=5)
    
    def filter_inventory(self, event=None):
        """Filter inventory based on current settings."""
        self.refresh_inventory_tab()
    
    def sell_item(self, item_id: str, count: int):
        """Sell an item."""
        success, coins = self.app.inventory.sell_item(item_id, count)
        if success:
            messagebox.showinfo("Sold", f"Sold for {coins:,} coins")
            self.refresh_tab_content("inventory")
        else:
            messagebox.showerror("Error", "Failed to sell item")
    
    def sell_duplicates(self):
        """Sell all duplicate items."""
        coins = self.app.inventory.sell_all_duplicates()
        if coins > 0:
            messagebox.showinfo("Sold", f"Sold duplicates for {coins:,} coins")
            self.refresh_tab_content("inventory")
        else:
            messagebox.showinfo("Info", "No duplicates to sell")
    
    def sell_by_rarity(self, rarity: str):
        """Sell all items of a specific rarity."""
        confirm = messagebox.askyesno(
            "Confirm",
            f"Sell all {rarity} items?"
        )
        if confirm:
            coins = self.app.inventory.sell_all_by_rarity(rarity)
            messagebox.showinfo("Sold", f"Sold for {coins:,} coins")
            self.refresh_tab_content("inventory")
    
    def create_collection_tab(self):
        """Create the collection tab."""
        self.collection_content = ctk.CTkFrame(self.content_frame)
        
        # Progress bar
        progress_frame = ctk.CTkFrame(self.collection_content, height=80)
        progress_frame.pack(fill="x", padx=10, pady=10)
        progress_frame.pack_propagate(False)
        
        ctk.CTkLabel(progress_frame, text="Collection Progress", 
                    font=("Arial", 14, "bold")).pack(pady=5)
        
        self.collection_progress = ctk.CTkProgressBar(progress_frame, width=400)
        self.collection_progress.pack(pady=5)
        
        self.collection_progress_label = ctk.CTkLabel(progress_frame, text="0%")
        self.collection_progress_label.pack()
        
        # Filter bar
        filter_bar = ctk.CTkFrame(self.collection_content, height=50)
        filter_bar.pack(fill="x", padx=10, pady=(0, 10))
        filter_bar.pack_propagate(False)
        
        ctk.CTkLabel(filter_bar, text="Filter:").pack(side="left", padx=5)
        self.collection_filter = ctk.CTkOptionMenu(
            filter_bar,
            values=["All", "Discovered", "Missing"],
            command=self.filter_collection
        )
        self.collection_filter.pack(side="left", padx=5)
        
        # Collection display
        self.collection_scroll = ctk.CTkScrollableFrame(self.collection_content)
        self.collection_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    
    def refresh_collection_tab(self):
        """Refresh the collection tab."""
        # Update progress
        total = self.app.collection.get_total_items_count()
        collected = self.app.collection.get_collection_count()
        percentage = self.app.collection.get_collection_percentage()
        
        self.collection_progress.set(percentage / 100)
        self.collection_progress_label.configure(
            text=f"{collected}/{total} ({percentage:.1f}%)"
        )
        
        # Clear collection display
        for widget in self.collection_scroll.winfo_children():
            widget.destroy()
        
        # Get items based on filter
        filter_type = self.collection_filter.get()
        
        if filter_type == "All":
            items = self.app.box_system._load_items()
        elif filter_type == "Discovered":
            items = self.app.collection.get_discovered_items()
        else:  # Missing
            items = self.app.collection.get_missing_items()
        
        # Display items
        for item in items:
            self.create_collection_item(item, filter_type)
    
    def create_collection_item(self, item: Dict, filter_type: str):
        """Create a single collection item display."""
        is_discovered = self.app.collection.has_item(item["id"])
        rarity = item["rarity"]
        color = self.app.box_system.get_rarity_color(rarity)
        rarity_icon = self.app.box_system.get_rarity_icon(rarity)
        category_emoji = self.get_category_emoji(item["category"])
        
        if filter_type == "Missing":
            bg_color = "#1a1a2e"
            text_color = "#666"
        else:
            bg_color = color if is_discovered else "#1a1a2e"
            text_color = "white" if is_discovered else "#666"
        
        item_frame = ctk.CTkFrame(
            self.collection_scroll,
            fg_color=bg_color,
            height=55,
            corner_radius=10
        )
        item_frame.pack(fill="x", padx=5, pady=2)
        item_frame.pack_propagate(False)
        
        # Category emoji
        emoji_text = category_emoji if is_discovered else "❓"
        ctk.CTkLabel(item_frame, text=emoji_text, font=("Segoe UI Emoji", 24), 
                    text_color=text_color).pack(side="left", padx=10)
        
        # Rarity icon
        if is_discovered:
            ctk.CTkLabel(item_frame, text=rarity_icon, font=("Segoe UI Emoji", 18), 
                        text_color=text_color).pack(side="left", padx=5)
        
        # Info
        name_text = item["name"] if is_discovered else "???"
        category_text = item["category"] if is_discovered else "???"
        
        ctk.CTkLabel(item_frame, text=name_text,
                    font=("Arial", 12, "bold"), text_color=text_color).pack(side="left", padx=8)
        ctk.CTkLabel(item_frame, text=category_text,
                    font=("Arial", 10), text_color=text_color).pack(side="left", padx=8)
        
        # Status
        status = "✅" if is_discovered else "🔒"
        ctk.CTkLabel(item_frame, text=status, font=("Segoe UI Emoji", 18), 
                    text_color=text_color).pack(side="right", padx=10)
    
    def filter_collection(self, choice):
        """Filter collection based on selection."""
        self.refresh_collection_tab()
    
    def create_shop_tab(self):
        """Create the shop tab."""
        self.shop_content = ctk.CTkFrame(self.content_frame)
        
        # Shop display
        self.shop_scroll = ctk.CTkScrollableFrame(self.shop_content)
        self.shop_scroll.pack(fill="both", expand=True, padx=10, pady=10)
    
    def refresh_shop_tab(self):
        """Refresh the shop tab."""
        # Clear shop display
        for widget in self.shop_scroll.winfo_children():
            widget.destroy()
        
        # Get available boxes
        boxes = self.app.shop.get_available_boxes()
        
        # Display boxes in grid
        for i, box in enumerate(boxes):
            self.create_shop_box(box, i)
    
    def create_shop_box(self, box: Dict, index: int):
        """Create a single shop box display."""
        can_afford = box["can_afford"]
        fg_color = "#2d5a3d" if can_afford else "#5a2d2d"
        
        box_frame = ctk.CTkFrame(
            self.shop_scroll,
            fg_color=fg_color,
            width=250,
            height=150
        )
        
        # Grid layout
        row = index // 3
        col = index % 3
        box_frame.grid(row=row, column=col, padx=10, pady=10)
        box_frame.grid_propagate(False)
        
        # Box name
        ctk.CTkLabel(box_frame, text=box["name"], font=("Arial", 14, "bold"),
                    text_color="white").pack(pady=10)
        
        # Price
        ctk.CTkLabel(box_frame, text=f"{box['price']:,} coins", 
                    font=("Arial", 12), text_color="white").pack(pady=5)
        
        # Buy button
        buy_btn = ctk.CTkButton(
            box_frame,
            text="Buy" if can_afford else "Can't Afford",
            command=lambda b=box: self.buy_box(b["id"]),
            state="normal" if can_afford else "disabled"
        )
        buy_btn.pack(pady=10)
    
    def buy_box(self, box_id: str):
        """Buy a box (without opening)."""
        success, msg = self.app.shop.purchase_box(box_id)
        if success:
            messagebox.showinfo("Purchased", msg)
            self.refresh_tab_content("shop")
        else:
            messagebox.showerror("Error", msg)
    
    def create_achievements_tab(self):
        """Create the achievements tab."""
        self.achievements_content = ctk.CTkFrame(self.content_frame)
        
        # Progress
        progress_frame = ctk.CTkFrame(self.achievements_content, height=60)
        progress_frame.pack(fill="x", padx=10, pady=10)
        progress_frame.pack_propagate(False)
        
        self.achievement_progress_label = ctk.CTkLabel(
            progress_frame,
            text="Achievements: 0/0",
            font=("Arial", 14, "bold")
        )
        self.achievement_progress_label.pack(pady=10)
        
        # Achievements display
        self.achievements_scroll = ctk.CTkScrollableFrame(self.achievements_content)
        self.achievements_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    
    def refresh_achievements_tab(self):
        """Refresh the achievements tab."""
        # Update progress
        summary = self.app.achievements.get_achievements_summary()
        self.achievement_progress_label.configure(
            text=f"Achievements: {summary['unlocked']}/{summary['total']} ({summary['percentage']:.1f}%)"
        )
        
        # Clear achievements display
        for widget in self.achievements_scroll.winfo_children():
            widget.destroy()
        
        # Get achievements
        achievements = self.app.achievements.get_achievements()
        
        # Display achievements
        for achievement in achievements:
            self.create_achievement_item(achievement)
    
    def create_achievement_item(self, achievement: Dict):
        """Create a single achievement item display."""
        is_unlocked = self.app.achievements.is_unlocked(achievement["id"])
        fg_color = "#2d5a3d" if is_unlocked else "gray30"
        
        item_frame = ctk.CTkFrame(
            self.achievements_scroll,
            fg_color=fg_color,
            height=80
        )
        item_frame.pack(fill="x", padx=5, pady=2)
        item_frame.pack_propagate(False)
        
        # Status
        status = "🏆" if is_unlocked else "🔒"
        ctk.CTkLabel(item_frame, text=status, font=("Arial", 24)).pack(side="left", padx=10)
        
        # Info
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.pack(side="left", padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(info_frame, text=achievement["name"], font=("Arial", 12, "bold"),
                    text_color="white").pack(anchor="w")
        ctk.CTkLabel(info_frame, text=achievement["description"], 
                    font=("Arial", 10), text_color="gray").pack(anchor="w")
        
        # Reward
        ctk.CTkLabel(item_frame, text=f"{achievement['reward']:,} coins", 
                    font=("Arial", 10, "bold"), text_color="#FFD700").pack(side="right", padx=10)
    
    def create_stats_tab(self):
        """Create the statistics tab."""
        self.stats_content = ctk.CTkFrame(self.content_frame)
        
        # Stats display
        self.stats_scroll = ctk.CTkScrollableFrame(self.stats_content)
        self.stats_scroll.pack(fill="both", expand=True, padx=10, pady=10)
    
    def refresh_stats_tab(self):
        """Refresh the statistics tab."""
        # Clear stats display
        for widget in self.stats_scroll.winfo_children():
            widget.destroy()
        
        # Get statistics
        player_data = self.app.save_manager.load_player_data()
        stats = player_data.get("statistics", {})
        
        # Create stat categories
        self.create_stat_category("General Statistics", [
            ("Total Boxes Opened", stats.get("total_boxes_opened", 0)),
            ("Play Time", self.format_play_time(stats.get("play_time", 0))),
            ("Items Collected", stats.get("items_collected", 0)),
            ("Items Sold", stats.get("items_sold", 0))
        ])
        
        self.create_stat_category("Coin Statistics", [
            ("Current Balance", self.app.shop.get_coin_balance()),
            ("Total Earned", stats.get("total_coin_earned", 0)),
            ("Total Spent", stats.get("coin_spent", 0)),
            ("Total Sell Value", stats.get("total_sell_value", 0))
        ])
        
        self.create_stat_category("Item Statistics", [
            ("Highest Value Item", stats.get("highest_value_item", 0)),
            ("Total Inventory Value", self.app.inventory.get_inventory_value()),
            ("Total Inventory Items", self.app.inventory.get_total_items()),
            ("Unique Items", self.app.inventory.get_unique_items_count())
        ])
        
        self.create_stat_category("Collection Statistics", [
            ("Collection Percentage", f"{self.app.collection.get_collection_percentage():.1f}%"),
            ("Completed Rarities", len(self.app.collection.get_completed_rarities())),
            ("Completed Categories", len(self.app.collection.get_completed_categories()))
        ])
        
        self.create_stat_category("Achievement Statistics", [
            ("Achievements Unlocked", stats.get("achievements_unlocked", 0)),
            ("Daily Streak", stats.get("daily_streak", 0)),
            ("Daily Rewards Claimed", stats.get("daily_rewards_claimed", 0))
        ])
    
    def create_stat_category(self, title: str, stats: List[tuple]):
        """Create a stat category section."""
        category_frame = ctk.CTkFrame(self.stats_scroll)
        category_frame.pack(fill="x", padx=5, pady=5)
        
        ctk.CTkLabel(category_frame, text=title, font=("Arial", 14, "bold")).pack(pady=5)
        
        for label, value in stats:
            stat_frame = ctk.CTkFrame(category_frame, fg_color="gray20")
            stat_frame.pack(fill="x", padx=5, pady=2)
            
            ctk.CTkLabel(stat_frame, text=label, font=("Arial", 11)).pack(side="left", padx=10, pady=5)
            ctk.CTkLabel(stat_frame, text=str(value), font=("Arial", 11, "bold")).pack(side="right", padx=10, pady=5)
    
    def format_play_time(self, seconds: int) -> str:
        """Format play time in human-readable format."""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}h {minutes}m"
    
    def claim_daily_reward(self):
        """Claim daily reward."""
        success, reward, msg = self.app.shop.claim_daily_reward()
        if success:
            messagebox.showinfo("Daily Reward", msg)
            self.refresh_tab_content(self.current_tab)
        else:
            messagebox.showinfo("Info", msg)
