# world/__init__.py
"""
World Module - Система мира Battle Heroes: Legends Arena

Этот модуль содержит все компоненты системы мира:
- Map - карта мира и навигация
- Locations - локации и зоны
- Quests - квесты и задания
- Events - мировые события
- NPCs - NPC в мире
- Travel - путешествия и транспорт
- Exploration - исследование мира

Это "окружение" игры - весь мир и взаимодействия через world модуль.
"""

from world.map import WorldMap, MapRegion, MapTile
from world.locations import Location, LocationType, Zone, Dungeon, City
from world.quests import Quest, QuestType, QuestManager, QuestObjective
from world.events import WorldEvent, EventType, EventManager

# Экспорт для удобного импорта
__all__ = [
    'WorldMap',
    'MapRegion',
    'MapTile',
    'Location',
    'LocationType',
    'Zone',
    'Dungeon',
    'City',
    'Quest',
    'QuestType',
    'QuestManager',
    'QuestObjective',
    'WorldEvent',
    'EventType',
    'EventManager',
]

# Версия модуля
__version__ = '1.0.0'
__author__ = 'Battle Heroes Team'


def initialize_world():
    """Инициализация модуля мира"""
    from utils.logger import GameLogger
    logger = GameLogger.get_instance()
    logger.info("World модуль инициализирован", "WORLD")
    return logger


# Тест модуля
if __name__ == "__main__":
    from ui.colors import Colors, bold, colorize
    
    print("\n" + "=" * 70)
    print(bold(colorize("🗺️ WORLD MODULE - TEST", Colors.CYAN)))
    print("=" * 70 + "\n")
    
    logger = initialize_world()
    
    print(f"{Colors.GREEN}✓ Map{Colors.RESET}")
    print(f"{Colors.GREEN}✓ Locations{Colors.RESET}")
    print(f"{Colors.GREEN}✓ Quests{Colors.RESET}")
    print(f"{Colors.GREEN}✓ Events{Colors.RESET}")
    
    print(f"\n{Colors.GOLD}ALL WORLD MODULES LOADED!{Colors.RESET}\n")