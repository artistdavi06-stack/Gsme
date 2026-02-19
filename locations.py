# world/locations.py
"""
Система локаций
Города, подземелья, зоны и точки интереса
"""

import time
from typing import Any, Dict, List, Optional, Tuple, Set
from enum import Enum, auto
from dataclasses import dataclass, field

from config import CONFIG
from utils.logger import GameLogger
from utils.randomizers import Randomizer
from ui.colors import Colors, bold, colorize


# ═══════════════════════════════════════════════════════════════
# ТИПЫ ЛОКАЦИЙ
# ═══════════════════════════════════════════════════════════════

class LocationType(Enum):
    """Типы локаций"""
    CITY = auto()
    TOWN = auto()
    VILLAGE = auto()
    DUNGEON = auto()
    RAID = auto()
    ARENA = auto()
    WILDERNESS = auto()
    CAVE = auto()
    RUINS = auto()
    TOWER = auto()
    TEMPLE = auto()
    FORTRESS = auto()
    CAMP = auto()
    PORT = auto()
    TAVERN = auto()
    SHOP = auto()
    SPECIAL = auto()


# ═══════════════════════════════════════════════════════════════
# ПОДТИПЫ ЛОКАЦИЙ
# ═══════════════════════════════════════════════════════════════

class LocationSubtype(Enum):
    """Подтипы локаций"""
    SAFE_ZONE = auto()
    PVP_ZONE = auto()
    PVE_ZONE = auto()
    CONTESTED = auto()
    SANCTUARY = auto()
    BATTLEGROUND = auto()
    HUB = auto()
    INSTANCE = auto()
    OPEN_WORLD = auto()


# ═══════════════════════════════════════════════════════════════
# КЛАСС ЛОКАЦИИ
# ═══════════════════════════════════════════════════════════════

@dataclass
class Location:
    """Локация"""
    location_id: str
    name: str
    name_ru: str
    location_type: LocationType
    subtype: LocationSubtype = LocationSubtype.OPEN_WORLD
    min_level: int = 1
    max_level: int = 100
    recommended_level: int = 1
    description: str = ""
    description_ru: str = ""
    icon: str = "📍"
    color: str = Colors.WHITE
    
    region_id: str = ""
    x: int = 0
    y: int = 0
    z: int = 0
    
    size_x: int = 100
    size_y: int = 100
    floors: int = 1
    
    npcs: List[str] = field(default_factory=list)
    enemies: List[str] = field(default_factory=list)
    bosses: List[str] = field(default_factory=list)
    quests: List[str] = field(default_factory=list)
    loot_tables: List[str] = field(default_factory=list)
    
    is_instanced: bool = False
    is_pvp: bool = False
    has_respawn: bool = True
    respawn_time: int = 300
    max_players: int = 1
    party_size: int = 1
    
    discovered: bool = False
    completed: bool = False
    completion_percent: float = 0.0
    times_visited: int = 0
    
    first_clear_reward: Dict[str, Any] = field(default_factory=dict)
    repeatable_reward: Dict[str, Any] = field(default_factory=dict)
    
    discovered_at: Optional[float] = None
    completed_at: Optional[float] = None
    last_visited: Optional[float] = None
    
    @property
    def is_dungeon(self) -> bool:
        return self.location_type in [LocationType.DUNGEON, LocationType.RAID]
    
    @property
    def is_safe_zone(self) -> bool:
        return self.subtype == LocationSubtype.SAFE_ZONE
    
    def discover(self):
        if not self.discovered:
            self.discovered = True
            self.discovered_at = time.time()
            self.times_visited += 1
            self.last_visited = time.time()
    
    def visit(self):
        self.times_visited += 1
        self.last_visited = time.time()
        if not self.discovered:
            self.discover()
    
    def complete(self):
        self.completed = True
        self.completed_at = time.time()
        self.completion_percent = 100.0
    
    def update_completion(self, percent: float):
        self.completion_percent = min(100.0, percent)
        if self.completion_percent >= 100:
            self.complete()
    
    def to_dict(self) -> Dict:
        return {
            'location_id': self.location_id,
            'name': self.name,
            'name_ru': self.name_ru,
            'location_type': self.location_type.name,
            'subtype': self.subtype.name,
            'min_level': self.min_level,
            'max_level': self.max_level,
            'recommended_level': self.recommended_level,
            'region_id': self.region_id,
            'x': self.x,
            'y': self.y,
            'discovered': self.discovered,
            'completed': self.completed,
            'completion_percent': self.completion_percent,
            'times_visited': self.times_visited,
            'discovered_at': self.discovered_at,
            'completed_at': self.completed_at,
        }


# ═══════════════════════════════════════════════════════════════
# ГОРОД
# ═══════════════════════════════════════════════════════════════

@dataclass
class City(Location):
    """Город - безопасная зона"""
    
    population: int = 0
    faction: str = ""
    services: List[str] = field(default_factory=list)
    shops: List[str] = field(default_factory=list)
    inns: List[str] = field(default_factory=list)
    banks: List[str] = field(default_factory=list)
    stables: List[str] = field(default_factory=list)
    guild_halls: List[str] = field(default_factory=list)
    auction_house: bool = False
    mailbox: bool = False
    teleport_hub: bool = False
    
    def __post_init__(self):
        self.location_type = LocationType.CITY
        self.subtype = LocationSubtype.SAFE_ZONE
        self.is_pvp = False
        self.max_players = 100


# ═══════════════════════════════════════════════════════════════
# ПОДЗЕМЕЛЬЕ
# ═══════════════════════════════════════════════════════════════

@dataclass
class Dungeon(Location):
    """Подземелье"""
    
    difficulty_modes: List[str] = field(default_factory=list)
    boss_count: int = 0
    trash_mobs: List[str] = field(default_factory=list)
    mechanics: List[str] = field(default_factory=list)
    time_limit: int = 0
    lockout_type: str = "weekly"
    lockout_reset: int = 7
    gear_level_required: int = 0
    
    def __post_init__(self):
        self.location_type = LocationType.DUNGEON
        self.subtype = LocationSubtype.INSTANCE
        self.is_pvp = False
        self.is_instanced = True
        self.has_respawn = False
        self.max_players = 5


# ═══════════════════════════════════════════════════════════════
# РЕЙД
# ═══════════════════════════════════════════════════════════════

@dataclass
class Raid(Location):
    """Рейд"""
    
    raid_size: List[int] = field(default_factory=lambda: [10, 25])
    wing_count: int = 0
    total_bosses: int = 0
    heroic_mode: bool = False
    mythic_mode: bool = False
    world_first: bool = False
    
    def __post_init__(self):
        self.location_type = LocationType.RAID
        self.subtype = LocationSubtype.INSTANCE
        self.is_pvp = False
        self.is_instanced = True
        self.has_respawn = False
        self.max_players = 25


# ═══════════════════════════════════════════════════════════════
# ЗОНА
# ═══════════════════════════════════════════════════════════════

@dataclass
class Zone(Location):
    """Зона открытого мира"""
    
    weather_types: List[str] = field(default_factory=list)
    resources: List[str] = field(default_factory=list)
    gathering_nodes: List[str] = field(default_factory=list)
    elite_areas: List[str] = field(default_factory=list)
    treasure_locations: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        self.location_type = LocationType.WILDERNESS
        self.subtype = LocationSubtype.OPEN_WORLD
        self.is_pvp = False
        self.max_players = 100


# ═══════════════════════════════════════════════════════════════
# МЕНЕДЖЕР ЛОКАЦИЙ
# ═══════════════════════════════════════════════════════════════

class LocationManager:
    """Менеджер локаций"""
    
    def __init__(self):
        """Инициализация менеджера"""
        self.locations: Dict[str, Location] = {}
        self.cities: Dict[str, City] = {}
        self.dungeons: Dict[str, Dungeon] = {}
        self.raids: Dict[str, Raid] = {}
        self.zones: Dict[str, Zone] = {}
        
        self.player_current_location: Optional[str] = None
        self.player_location_history: List[str] = []
        
        self.logger = GameLogger.get_instance()
        self.randomizer = Randomizer.get_instance()
        
        self._initialize_default_locations()
        
        self.logger.info("LocationManager инициализирован", "WORLD")
    
    def _initialize_default_locations(self):
        """Инициализировать стандартные локации"""
        # Стартовый город
        starter_city = City(
            location_id='starter_city',
            name='New Haven',
            name_ru='Новая Гавань',
            location_type=LocationType.CITY,
            min_level=1,
            max_level=15,
            recommended_level=1,
            description='Starting city for new adventurers',
            description_ru='Стартовый город для новых искателей приключений',
            icon='🏰',
            region_id='starter',
            x=50,
            y=50,
            population=5000,
            faction='Alliance',
            services=['healer', 'merchant', 'trainer', 'bank'],
            shops=['general', 'weapon', 'armor'],
            auction_house=True,
            mailbox=True,
            teleport_hub=True,
        )
        
        self.locations['starter_city'] = starter_city
        self.cities['starter_city'] = starter_city
        
        # Первое подземелье
        first_dungeon = Dungeon(
            location_id='first_dungeon',
            name='Caverns of Loss',
            name_ru='Пещеры Потерь',
            location_type=LocationType.DUNGEON,
            min_level=10,
            max_level=15,
            recommended_level=12,
            description='Ancient caverns filled with undead',
            description_ru='Древние пещеры заполненные нежитью',
            icon='💀',
            region_id='starter',
            x=80,
            y=80,
            size_x=200,
            size_y=200,
            floors=3,
            boss_count=3,
            difficulty_modes=['normal', 'heroic'],
            time_limit=3600,
            lockout_type='daily',
            first_clear_reward={'gold': 500, 'xp': 5000},
        )
        
        self.locations['first_dungeon'] = first_dungeon
        self.dungeons['first_dungeon'] = first_dungeon
        
        # Зона
        starter_zone = Zone(
            location_id='starter_zone',
            name='Green Fields',
            name_ru='Зеленые Поля',
            location_type=LocationType.WILDERNESS,
            min_level=1,
            max_level=10,
            recommended_level=5,
            description='Peaceful fields near the starting city',
            description_ru='Мирные поля возле стартового города',
            icon='🌾',
            region_id='starter',
            x=50,
            y=100,
            size_x=500,
            size_y=500,
            weather_types=['sunny', 'rainy', 'cloudy'],
            resources=['herb', 'ore', 'leather'],
            treasure_locations=['chest_1', 'chest_2', 'chest_3'],
        )
        
        self.locations['starter_zone'] = starter_zone
        self.zones['starter_zone'] = starter_zone
        
        self.logger.info("Стандартные локации инициализированы", "WORLD")
    
    def add_location(self, location: Location):
        """Добавить локацию"""
        self.locations[location.location_id] = location
        
        if isinstance(location, City):
            self.cities[location.location_id] = location
        elif isinstance(location, Dungeon):
            self.dungeons[location.location_id] = location
        elif isinstance(location, Raid):
            self.raids[location.location_id] = location
        elif isinstance(location, Zone):
            self.zones[location.location_id] = location
        
        self.logger.info(f"Добавлена локация: {location.name_ru}", "WORLD")
    
    def get_location(self, location_id: str) -> Optional[Location]:
        """Получить локацию по ID"""
        return self.locations.get(location_id)
    
    def enter_location(self, player: Any, location_id: str) -> Tuple[bool, str]:
        """Войти в локацию"""
        location = self.get_location(location_id)
        
        if not location:
            return False, "Локация не найдена"
        
        if hasattr(player, 'level'):
            if player.level < location.min_level:
                return False, f"Требуется уровень {location.min_level}"
            if player.level > location.max_level:
                return False, f"Максимальный уровень {location.max_level}"
        
        location.visit()
        
        if self.player_current_location:
            self.player_location_history.append(self.player_current_location)
        
        self.player_current_location = location_id
        
        self.logger.info(f"{player.name if hasattr(player, 'name') else 'Игрок'} вошел в {location.name_ru}", "WORLD")
        
        return True, ""
    
    def leave_location(self, player: Any) -> bool:
        """Выйти из локации"""
        if self.player_current_location:
            location = self.get_location(self.player_current_location)
            if location:
                self.logger.info(f"{player.name if hasattr(player, 'name') else 'Игрок'} покинул {location.name_ru}", "WORLD")
            
            self.player_location_history.append(self.player_current_location)
            self.player_current_location = None
            return True
        
        return False
    
    def get_locations_by_type(self, location_type: LocationType) -> List[Location]:
        """Получить локации по типу"""
        return [loc for loc in self.locations.values() if loc.location_type == location_type]
    
    def get_locations_by_level(self, min_level: int, max_level: int) -> List[Location]:
        """Получить локации по уровню"""
        return [
            loc for loc in self.locations.values()
            if loc.min_level <= max_level and loc.max_level >= min_level
        ]
    
    def get_discovered_locations(self) -> List[Location]:
        """Получить открытые локации"""
        return [loc for loc in self.locations.values() if loc.discovered]
    
    def get_completed_locations(self) -> List[Location]:
        """Получить завершенные локации"""
        return [loc for loc in self.locations.values() if loc.completed]
    
    def get_location_progress(self, location_id: str) -> float:
        """Получить прогресс локации"""
        location = self.get_location(location_id)
        if location:
            return location.completion_percent
        return 0.0
    
    def discover_location(self, location_id: str) -> bool:
        """Открыть локацию"""
        location = self.get_location(location_id)
        if location:
            location.discover()
            return True
        return False
    
    def get_statistics(self) -> Dict:
        """Получить статистику"""
        return {
            'total_locations': len(self.locations),
            'cities': len(self.cities),
            'dungeons': len(self.dungeons),
            'raids': len(self.raids),
            'zones': len(self.zones),
            'discovered': len(self.get_discovered_locations()),
            'completed': len(self.get_completed_locations()),
            'current_location': self.player_current_location,
        }
    
    def print_locations(self, filter_type: LocationType = None):
        """Вывести локации"""
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' ЛОКАЦИИ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        locations = self.locations.values()
        if filter_type:
            locations = [loc for loc in locations if loc.location_type == filter_type]
        
        for location in locations:
            status = "✓" if location.discovered else "🔒"
            completed = " [Завершено]" if location.completed else ""
            
            print(f"  {status} {location.icon} {location.name_ru}{completed}")
            print(f"     Уровень: {location.min_level}-{location.max_level}")
            print(f"     Тип: {location.location_type.name}")
            print(f"     Посещений: {location.times_visited}")
            if location.discovered:
                print(f"     Прогресс: {location.completion_percent:.1f}%")
            print()
        
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'locations': {lid: loc.to_dict() for lid, loc in self.locations.items()},
            'player_current_location': self.player_current_location,
            'player_location_history': self.player_location_history[-20:],
        }
    
    def from_dict(self, data: Dict):
        """Десериализовать"""
        self.player_current_location = data.get('player_current_location')
        self.player_location_history = data.get('player_location_history', [])
        
        for location_id, location_data in data.get('locations', {}).items():
            if location_id in self.locations:
                location = self.locations[location_id]
                location.discovered = location_data.get('discovered', False)
                location.completed = location_data.get('completed', False)
                location.completion_percent = location_data.get('completion_percent', 0.0)
                location.times_visited = location_data.get('times_visited', 0)
                location.discovered_at = location_data.get('discovered_at')
                location.completed_at = location_data.get('completed_at')


# ═══════════════════════════════════════════════════════════════
# ТЕСТИРОВАНИЕ
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    from ui.colors import Colors, bold, colorize
    from entities.unit import Unit, UnitType
    
    print("\n" + "=" * 70)
    print(bold(colorize("📍 LOCATIONS SYSTEM TEST", Colors.CYAN)))
    print("=" * 70 + "\n")
    
    location_manager = LocationManager()
    
    print(f"{Colors.GREEN}✓ LocationManager создан{Colors.RESET}")
    print(f"  Всего локаций: {len(location_manager.locations)}")
    print(f"  Городов: {len(location_manager.cities)}")
    print(f"  Подземелий: {len(location_manager.dungeons)}")
    print(f"  Зон: {len(location_manager.zones)}\n")
    
    player = Unit("Тестовый Игрок", UnitType.HERO, level=12)
    
    print(f"{Colors.YELLOW}Вход в локации:{Colors.RESET}\n")
    
    success, reason = location_manager.enter_location(player, 'starter_city')
    print(f"  Стартовый город: {'✓' if success else '✗'} {reason}")
    
    success, reason = location_manager.enter_location(player, 'first_dungeon')
    print(f"  Подземелье: {'✓' if success else '✗'} {reason}")
    
    print(f"\n{Colors.YELLOW}Статистика:{Colors.RESET}")
    stats = location_manager.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print(f"\n{Colors.YELLOW}Все локации:{Colors.RESET}")
    location_manager.print_locations()
    
    print(f"\n{Colors.GREEN}✓ LOCATIONS TEST COMPLETE!{Colors.RESET}\n")