# Random Box Simulator

A modern Python desktop game built with CustomTkinter where players open mystery boxes to collect items and complete their collection book.

## Features

- **14 Box Types**: Basic, Rare, Epic, Legendary, Myth, Cosmic, Meme, Animal, Food, Fantasy, Robot, Halloween, Christmas, and Secret boxes
- **10 Rarity Tiers**: Common, Uncommon, Rare, Epic, Legendary, Mythic, Ancient, Divine, Celestial, and Secret
- **300+ Items**: Procedurally generated items across 25 categories
- **100+ Achievements**: Track your progress and unlock rewards
- **Modern UI**: Dark theme with CustomTkinter, rounded corners, and smooth animations
- **Inventory System**: Search, filter, sort, and sell items
- **Collection Book**: Track discovered items and completion progress
- **Shop**: Purchase boxes with coins
- **Daily Rewards**: Claim daily coins with streak bonuses
- **Statistics**: Track play time, earnings, and collection progress

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Game

```bash
python main.py
```

## Project Structure

```
gabut-game/
├── main.py                    # Application entry point
├── ui.py                      # Main UI components
├── box_system.py              # Box opening logic
├── inventory.py               # Inventory management
├── collection.py              # Collection tracking
├── shop.py                    # Shop system
├── achievements.py            # Achievement system
├── save_manager.py            # Save/load system
├── animation.py               # Animation utilities
├── requirements.txt           # Dependencies
├── database/
│   ├── items.json            # Item database
│   ├── boxes.json            # Box configurations
│   ├── rarities.json         # Rarity configurations
│   ├── achievements.json     # Achievement definitions
│   └── player.json           # Player save data
└── assets/                   # Placeholder for assets
```

## Game Systems

### Box System
- Each box has different prices and rarity weights
- Higher-tier boxes have better chances for rare items
- Some boxes are category-specific

### Rarity System
- Each rarity has unique colors, icons, and animation speeds
- Rarer items have higher values and sell prices
- Secret rarity is extremely rare (0.1% chance)

### Inventory
- Search items by name
- Filter by rarity and category
- Sort by name, value, or rarity
- Sell individual items or bulk sell duplicates

### Collection
- Track all discovered items
- View missing items
- Monitor completion percentage
- Track rarity and category completion

### Achievements
- 100+ achievements to unlock
- Coin rewards for completion
- Progress tracking
- Various achievement types (collection, economy, time-based)

### Economy
- Earn coins from selling items
- Daily rewards with streak bonuses
- Achievement rewards
- Spend coins on boxes

## Adding Content

All game data is stored in JSON files, making it easy to add new content:

### Adding New Items
Edit `database/items.json` and add new item entries following the existing structure:
```json
{
  "name": "Item Name",
  "id": "item_XXXX",
  "rarity": "Rarity",
  "value": 1000,
  "description": "Description",
  "image": "path/to/image.png",
  "category": "Category",
  "box": ["box_id1", "box_id2"],
  "sell_price": 500
}
```

### Adding New Boxes
Edit `database/boxes.json` and add new box entries:
```json
{
  "id": "box_id",
  "name": "Box Name",
  "price": 1000,
  "rarity_weights": {
    "Common": 30,
    "Rare": 20
  },
  "allowed_categories": ["Category1", "Category2"]
}
```

### Adding New Achievements
Edit `database/achievements.json` and add new achievement entries:
```json
{
  "id": "achievement_id",
  "name": "Achievement Name",
  "description": "Description",
  "condition": {
    "type": "condition_type",
    "value": 100
  },
  "reward": 1000
}
```

## Save System

Player progress is automatically saved to `database/player.json`. The save includes:
- Coin balance
- Inventory
- Collection progress
- Unlocked achievements
- Statistics
- Settings

## Controls

- **Tab Navigation**: Click tabs to switch between game sections
- **Box Opening**: Select a box and click "Open Box" or "Open 10 Boxes"
- **Inventory**: Click items to view details, use filters to narrow down
- **Selling**: Click "Sell" buttons or use bulk sell options
- **Daily Reward**: Click the daily reward button in the header

## Tips

- Start with Basic Boxes to build up coins
- Sell duplicate items to fund box purchases
- Focus on completing one category at a time
- Claim daily rewards every day for streak bonuses
- Higher-tier boxes are better for rare items but cost more

## License

This project is open source and available for educational purposes.
