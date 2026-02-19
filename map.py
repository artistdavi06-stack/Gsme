# world/map.py
"""
Система карты мира
Навигация, регионы, исследование

Функционал:
- Глобальная карта мира
- Регионы и зоны
- Система тумана войны
- Точки интереса
- Маршруты путешествий
- Открытие областей
- Мини-карта
- Телепорты и waypoints
"""

import math
import time
from typing import Any, Dict, List, Optional, Tuple, Set
from enum import Enum, auto
from dataclasses import dataclass, field

from config import CONFIG
from utils.logger import GameLogger
from utils.randomizers import Randomizer
from ui.colors import Colors, bold, colorize


# ═══════════════════════════════════════════════════════════════
# ТИПЫ РЕГИОНОВ
# ═══════════════════════════════════════════════════════════════

class RegionType(Enum):
    """Типы регионов"""
    STARTER = auto()        # Стартовый
    PLAINS = auto()         # Равнины
    FOREST = auto()         # Лес
    MOUNTAIN = auto()       # Горы
    DESERT = auto()         # Пустыня
    SWAMP = auto()          # Болото
    TUNDRA = auto()         # Тундра
    VOLCANIC = auto()       # Вулканический
    COASTAL = auto()        # Прибрежный
    UNDERGROUND = auto()    # Подземный
    FLOATING = auto()       # Плавающий
    DIMENSIONAL = auto()    # Измерение


# ═══════════════════════════════════════════════════════════════
# УРОВЕНЬ ОПАСНОСТИ
# ═══════════════════════════════════════════════════════════════

class DangerLevel(Enum):
    """Уровень опасности"""
    SAFE = auto()           # Безопасно (1-10)
    LOW = auto()            # Низкий (10-20)
    MEDIUM = auto()         # Средний (20-40)
    HIGH = auto()           # Высокий (40-60)
    DANGEROUS = auto()      # Опасно (60-80)
    DEADLY = auto()         # Смертельно (80-100)
    EXTREME = auto()        # Экстремально (100+)
    
    @property
    def color(self) -> str:
        colors = {
            DangerLevel.SAFE: Colors.GREEN,
            DangerLevel.LOW: Colors.LIME if hasattr(Colors, 'LIME') else Colors.GREEN,
            DangerLevel.MEDIUM: Colors.YELLOW,
            DangerLevel.HIGH: Colors.ORANGE,
            DangerLevel.DANGEROUS: Colors.RED,
            DangerLevel.DEADLY: Colors.MAGENTA,
            DangerLevel.EXTREME: Colors.DIM if hasattr(Colors, 'DIM') else Colors.WHITE,
        }
        return colors.get(self, Colors.WHITE)
    
    @property
    def name_ru(self) -> str:
        names = {
            DangerLevel.SAFE: 'Безопасно',
            DangerLevel.LOW: 'Низкий',
            DangerLevel.MEDIUM: 'Средний',
            DangerLevel.HIGH: 'Высокий',
            DangerLevel.DANGEROUS: 'Опасно',
            DangerLevel.DEADLY: 'Смертельно',
            DangerLevel.EXTREME: 'Экстремально',
        }
        return names.get(self, 'Неизвестно')


# ═══════════════════════════════════════════════════════════════
# КЛЕТКА КАРТЫ
# ═══════════════════════════════════════════════════════════════

@dataclass
class MapTile:
    """
    Клетка карты
    
    Представляет одну клетку на карте мира
    """
    x: int
    y: int
    tile_type: str = "grass"
    elevation: int = 0
    explored: bool = False
    visible: bool = False
    blocked: bool = False
    location_id: Optional[str] = None
    encounter_chance: float = 0.0
    resources: List[str] = field(default_factory=list)
    landmarks: List[str] = field(default_factory=list)
    
    @property
    def is_discovered(self) -> bool:
        """Проверить открыта ли клетка"""
        return self.explored
    
    @property
    def is_passable(self) -> bool:
        """Проверить проходима ли клетка"""
        return not self.blocked
    
    def discover(self):
        """Открыть клетку"""
        self.explored = True
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'x': self.x,
            'y': self.y,
            'tile_type': self.tile_type,
            'elevation': self.elevation,
            'explored': self.explored,
            'visible': self.visible,
            'blocked': self.blocked,
            'location_id': self.location_id,
            'encounter_chance': self.encounter_chance,
            'resources': self.resources,
            'landmarks': self.landmarks,
        }


# ═══════════════════════════════════════════════════════════════
# РЕГИОН КАРТЫ
# ═══════════════════════════════════════════════════════════════

@dataclass
class MapRegion:
    """
    Регион карты
    
    Крупная область на карте мира
    """
    region_id: str
    name: str
    name_ru: str
    region_type: RegionType
    danger_level: DangerLevel
    min_level: int = 1
    max_level: int = 100
    size_x: int = 100
    size_y: int = 100
    description: str = ""
    description_ru: str = ""
    icon: str = "📍"
    color: str = Colors.WHITE
    music_track: str = ""
    weather_types: List[str] = field(default_factory=list)
    creatures: List[str] = field(default_factory=list)
    resources: List[str] = field(default_factory=list)
    locations: List[str] = field(default_factory=list)
    discovered: bool = False
    completion_percent: float = 0.0
    
    @property
    def recommended_level(self) -> str:
        """Рекомендуемый уровень"""
        return f"{self.min_level}-{self.max_level}"
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'region_id': self.region_id,
            'name': self.name,
            'name_ru': self.name_ru,
            'region_type': self.region_type.name,
            'danger_level': self.danger_level.name,
            'min_level': self.min_level,
            'max_level': self.max_level,
            'description': self.description,
            'description_ru': self.description_ru,
            'icon': self.icon,
            'discovered': self.discovered,
            'completion_percent': self.completion_percent,
            'locations': self.locations,
        }


# ═══════════════════════════════════════════════════════════════
# ТОЧКА ПУТЕШЕСТВИЯ
# ═══════════════════════════════════════════════════════════════

@dataclass
class Waypoint:
    """
    Точка путешествия
    
    Точки для быстрой телепортации
    """
    waypoint_id: str
    name: str
    name_ru: str
    x: int
    y: int
    region_id: str
    unlocked: bool = False
    connected_waypoints: List[str] = field(default_factory=list)
    travel_cost: int = 0
    location_id: Optional[str] = None
    
    def unlock(self):
        """Разблокировать точку"""
        self.unlocked = True
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'waypoint_id': self.waypoint_id,
            'name': self.name,
            'name_ru': self.name_ru,
            'x': self.x,
            'y': self.y,
            'region_id': self.region_id,
            'unlocked': self.unlocked,
            'connected_waypoints': self.connected_waypoints,
            'travel_cost': self.travel_cost,
        }


# ═══════════════════════════════════════════════════════════════
# КЛАСС КАРТЫ МИРА
# ═══════════════════════════════════════════════════════════════

class WorldMap:
    """
    Карта мира
    
    Управляет всей картой и навигацией
    """
    
    def __init__(self, world_name: str = "Legends Arena"):
        """
        Инициализация карты
        
        Args:
            world_name: Название мира
        """
        self.world_name = world_name
        self.regions: Dict[str, MapRegion] = {}
        self.tiles: Dict[str, Dict[str, MapTile]] = {}
        self.waypoints: Dict[str, Waypoint] = {}
        self.discovered_regions: Set[str] = set()
        
        # Игрок
        self.player_x = 0
        self.player_y = 0
        self.current_region: Optional[str] = None
        
        # Туман войны
        self.fog_of_war = True
        self.view_distance = 5
        
        # Система
        self.logger = GameLogger.get_instance()
        self.randomizer = Randomizer.get_instance()
        
        self.logger.info(f"WorldMap создан: {world_name}", "WORLD")
    
    def add_region(self, region: MapRegion):
        """
        Добавить регион
        
        Args:
            region: Регион для добавления
        """
        self.regions[region.region_id] = region
        
        # Инициализация tiles
        self.tiles[region.region_id] = {}
        
        for x in range(region.size_x):
            self.tiles[region.region_id][x] = {}
            for y in range(region.size_y):
                self.tiles[region.region_id][x][y] = MapTile(x=x, y=y)
        
        self.logger.info(f"Добавлен регион: {region.name_ru}", "WORLD")
    
    def get_region(self, region_id: str) -> Optional[MapRegion]:
        """Получить регион по ID"""
        return self.regions.get(region_id)
    
    def get_tile(self, region_id: str, x: int, y: int) -> Optional[MapTile]:
        """Получить клетку карты"""
        if region_id in self.tiles:
            if x in self.tiles[region_id]:
                return self.tiles[region_id][x].get(y)
        return None
    
    def discover_region(self, region_id: str):
        """
        Открыть регион
        
        Args:
            region_id: ID региона
        """
        if region_id in self.regions:
            self.regions[region_id].discovered = True
            self.discovered_regions.add(region_id)
            self.logger.info(f"Регион открыт: {region_id}", "WORLD")
    
    def move_player(self, x: int, y: int, region_id: str = None) -> Tuple[bool, str]:
        """
        Переместить игрока
        
        Args:
            x: Новая координата X
            y: Новая координата Y
            region_id: ID региона (None = текущий)
        
        Returns:
            (успех, причина если нет)
        """
        if region_id is None:
            region_id = self.current_region
        
        if not region_id:
            return False, "Регион не выбран"
        
        region = self.get_region(region_id)
        if not region:
            return False, "Регион не найден"
        
        # Проверка границ
        if x < 0 or x >= region.size_x:
            return False, "Неверная координата X"
        if y < 0 or y >= region.size_y:
            return False, "Неверная координата Y"
        
        # Проверка проходимости
        tile = self.get_tile(region_id, x, y)
        if tile and not tile.is_passable:
            return False, "Клетка непроходима"
        
        # Перемещение
        self.player_x = x
        self.player_y = y
        self.current_region = region_id
        
        # Открытие клетки
        if tile:
            tile.discover()
        
        # Обновление видимости
        self._update_visibility(region_id)
        
        return True, ""
    
    def _update_visibility(self, region_id: str):
        """Обновить видимость вокруг игрока"""
        if not self.fog_of_war:
            return
        
        region = self.get_region(region_id)
        if not region:
            return
        
        # Сброс видимости
        for x in self.tiles[region_id]:
            for y in self.tiles[region_id][x]:
                self.tiles[region_id][x][y].visible = False
        
        # Обновление видимости вокруг игрока
        for dx in range(-self.view_distance, self.view_distance + 1):
            for dy in range(-self.view_distance, self.view_distance + 1):
                distance = math.sqrt(dx*dx + dy*dy)
                if distance <= self.view_distance:
                    x = self.player_x + dx
                    y = self.player_y + dy
                    
                    if 0 <= x < region.size_x and 0 <= y < region.size_y:
                        tile = self.get_tile(region_id, x, y)
                        if tile:
                            tile.visible = True
    
    def add_waypoint(self, waypoint: Waypoint):
        """
        Добавить точку путешествия
        
        Args:
            waypoint: Точка для добавления
        """
        self.waypoints[waypoint.waypoint_id] = waypoint
        self.logger.info(f"Добавлена точка: {waypoint.name_ru}", "WORLD")
    
    def unlock_waypoint(self, waypoint_id: str) -> bool:
        """
        Разблокировать точку
        
        Args:
            waypoint_id: ID точки
        
        Returns:
            True если успешно
        """
        if waypoint_id in self.waypoints:
            self.waypoints[waypoint_id].unlock()
            return True
        return False
    
    def get_unlocked_waypoints(self) -> List[Waypoint]:
        """Получить разблокированные точки"""
        return [w for w in self.waypoints.values() if w.unlocked]
    
    def fast_travel(self, from_waypoint: str, to_waypoint: str) -> Tuple[bool, str, int]:
        """
        Быстрое путешествие
        
        Args:
            from_waypoint: Откуда
            to_waypoint: Куда
        
        Returns:
            (успех, причина, стоимость)
        """
        if from_waypoint not in self.waypoints:
            return False, "Точка отправления не найдена", 0
        if to_waypoint not in self.waypoints:
            return False, "Точка назначения не найдена", 0
        
        from_wp = self.waypoints[from_waypoint]
        to_wp = self.waypoints[to_waypoint]
        
        if not from_wp.unlocked:
            return False, "Точка отправления не разблокирована", 0
        if not to_wp.unlocked:
            return False, "Точка назначения не разблокирована", 0
        
        cost = to_wp.travel_cost
        
        return True, "", cost
    
    def get_distance(self, 
                    region_id: str,
                    x1: int, y1: int,
                    x2: int, y2: int) -> float:
        """
        Вычислить расстояние
        
        Args:
            region_id: ID региона
            x1, y1: Координаты 1
            x2, y2: Координаты 2
        
        Returns:
            Расстояние
        """
        return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
    
    def get_exploration_progress(self, region_id: str) -> float:
        """
        Получить прогресс исследования
        
        Args:
            region_id: ID региона
        
        Returns:
            Процент (0-100)
        """
        region = self.get_region(region_id)
        if not region:
            return 0.0
        
        total_tiles = region.size_x * region.size_y
        explored_tiles = 0
        
        for x in self.tiles.get(region_id, {}):
            for y in self.tiles[region_id][x]:
                if self.tiles[region_id][x][y].explored:
                    explored_tiles += 1
        
        if total_tiles == 0:
            return 0.0
        
        return (explored_tiles / total_tiles) * 100
    
    def get_statistics(self) -> Dict:
        """Получить статистику карты"""
        return {
            'total_regions': len(self.regions),
            'discovered_regions': len(self.discovered_regions),
            'total_waypoints': len(self.waypoints),
            'unlocked_waypoints': len(self.get_unlocked_waypoints()),
            'player_position': (self.player_x, self.player_y, self.current_region),
        }
    
    def print_map(self, region_id: str = None):
        """Вывести карту"""
        if region_id is None:
            region_id = self.current_region
        
        if not region_id:
            print(f"  {Colors.DIM}Регион не выбран{Colors.RESET}")
            return
        
        region = self.get_region(region_id)
        if not region:
            return
        
        print(f"\n{Colors.CYAN}{'═' * 60}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{f' {region.icon} {region.name_ru} '.center(60)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 60}{Colors.RESET}\n")
        
        print(f"  {Colors.GOLD}Регион:{Colors.RESET} {region.name_ru}")
        print(f"  {Colors.GOLD}Тип:{Colors.RESET} {region.region_type.name}")
        print(f"  {Colors.GOLD}Опасность:{Colors.RESET} {region.danger_level.color}{region.danger_level.name_ru}{Colors.RESET}")
        print(f"  {Colors.GOLD}Уровни:{Colors.RESET} {region.recommended_level}")
        print(f"  {Colors.GOLD}Исследование:{Colors.RESET} {self.get_exploration_progress(region_id):.1f}%")
        
        print(f"\n  {Colors.YELLOW}Позиция игрока:{Colors.RESET} ({self.player_x}, {self.player_y})")
        
        # Мини-карта (упрощенная)
        print(f"\n  {Colors.YELLOW}Мини-карта:{Colors.RESET}\n")
        
        display_range = 3
        for dy in range(-display_range, display_range + 1):
            line = "  "
            for dx in range(-display_range, display_range + 1):
                x = self.player_x + dx
                y = self.player_y + dy
                
                if x == self.player_x and y == self.player_y:
                    line += f"{Colors.GREEN}[@]{Colors.RESET}"
                elif 0 <= x < region.size_x and 0 <= y < region.size_y:
                    tile = self.get_tile(region_id, x, y)
                    if tile and tile.visible:
                        if tile.blocked:
                            line += f"{Colors.RED}[#]{Colors.RESET}"
                        elif tile.location_id:
                            line += f"{Colors.GOLD}[!]{Colors.RESET}"
                        else:
                            line += f"{Colors.DIM}[.]{Colors.RESET}"
                    else:
                        line += f"{Colors.DIM}[?]{Colors.RESET}"
                else:
                    line += "   "
            print(line)
        
        print(f"\n{Colors.CYAN}{'═' * 60}{Colors.RESET}\n")
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'world_name': self.world_name,
            'regions': {rid: r.to_dict() for rid, r in self.regions.items()},
            'waypoints': {wid: w.to_dict() for wid, w in self.waypoints.items()},
            'discovered_regions': list(self.discovered_regions),
            'player_x': self.player_x,
            'player_y': self.player_y,
            'current_region': self.current_region,
        }
    
    def from_dict(self, data: Dict):
        """Десериализовать"""
        self.world_name = data.get('world_name', 'Legends Arena')
        self.player_x = data.get('player_x', 0)
        self.player_y = data.get('player_y', 0)
        self.current_region = data.get('current_region')
        self.discovered_regions = set(data.get('discovered_regions', []))
        
        for region_id, region_data in data.get('regions', {}).items():
            if region_id in self.regions:
                region = self.regions[region_id]
                region.discovered = region_data.get('discovered', False)
                region.completion_percent = region_data.get('completion_percent', 0.0)
        
        for waypoint_id, waypoint_data in data.get('waypoints', {}).items():
            if waypoint_id in self.waypoints:
                waypoint = self.waypoints[waypoint_id]
                waypoint.unlocked = waypoint_data.get('unlocked', False)


# ═══════════════════════════════════════════════════════════════
# ТЕСТИРОВАНИЕ
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    from ui.colors import Colors, bold, colorize
    
    print("\n" + "=" * 70)
    print(bold(colorize("🗺️ WORLD MAP TEST", Colors.CYAN)))
    print("=" * 70 + "\n")
    
    # Создание карты
    world_map = WorldMap("Legends Arena")
    
    print(f"{Colors.GREEN}✓ WorldMap создан{Colors.RESET}")
    print(f"  Мир: {world_map.world_name}\n")
    
    # Добавление региона
    starter_region = MapRegion(
        region_id='starter',
        name='Starter Valley',
        name_ru='Долина Новичков',
        region_type=RegionType.STARTER,
        danger_level=DangerLevel.SAFE,
        min_level=1,
        max_level=10,
        size_x=50,
        size_y=50,
        description='Safe starting area for new adventurers',
        description_ru='Безопасная стартовая зона для новых искателей приключений',
        icon='🏞️',
    )
    
    world_map.add_region(starter_region)
    world_map.discover_region('starter')
    
    print(f"  {Colors.GREEN}✓{Colors.RESET} Регион добавлен: {starter_region.name_ru}")
    
    # Добавление точки
    waypoint = Waypoint(
        waypoint_id='starter_town',
        name='Starter Town',
        name_ru='Стартовый Город',
        x=25,
        y=25,
        region_id='starter',
        unlocked=True,
        travel_cost=0,
    )
    
    world_map.add_waypoint(waypoint)
    print(f"  {Colors.GREEN}✓{Colors.RESET} Точка добавлена: {waypoint.name_ru}")
    
    # Перемещение
    print(f"\n  {Colors.YELLOW}Перемещение:{Colors.RESET}")
    success, reason = world_map.move_player(25, 25, 'starter')
    print(f"    Переход в (25, 25): {'✓' if success else '✗'} {reason}")
    
    # Вывод карты
    print(f"\n  {Colors.YELLOW}Карта:{Colors.RESET}")
    world_map.print_map('starter')
    
    # Статистика
    print(f"  {Colors.YELLOW}Статистика:{Colors.RESET}")
    stats = world_map.get_statistics()
    for key, value in stats.items():
        print(f"    {key}: {value}")
    
    print(f"\n{Colors.GREEN}✓ WORLD MAP TEST COMPLETE!{Colors.RESET}\n")