# world/events.py
"""
Система мировых событий
Динамические события в мире игры

Функционал:
- Типы событий (вторжение, праздник, босс)
- Расписание событий
- Награды за участие
- Прогресс события
- Лидерборды событий
- Сезонные события
- Уникальные события
"""

import time
import random
from typing import Any, Dict, List, Optional, Tuple, Set, Callable
from enum import Enum, auto
from dataclasses import dataclass, field

from config import CONFIG
from utils.logger import GameLogger
from utils.randomizers import Randomizer
from ui.colors import Colors, bold, colorize


# ═══════════════════════════════════════════════════════════════
# ТИПЫ СОБЫТИЙ
# ═══════════════════════════════════════════════════════════════

class EventType(Enum):
    """Типы событий"""
    INVASION = auto()       # Вторжение
    WORLD_BOSS = auto()     # Мировой босс
    HOLIDAY = auto()        # Праздник
    TOURNAMENT = auto()     # Турнир
    GATHERING = auto()      # Сбор ресурсов
    RAID = auto()           # Рейд событие
    PVP = auto()            # PvP событие
    DUNGEON = auto()        # Подземелье событие
    QUEST = auto()          # Квест событие
    SPECIAL = auto()        # Особенное


# ═══════════════════════════════════════════════════════════════
# СТАТУС СОБЫТИЯ
# ═══════════════════════════════════════════════════════════════

class EventStatus(Enum):
    """Статус события"""
    SCHEDULED = auto()      # Запланировано
    ACTIVE = auto()         # Активно
    WARNING = auto()        # Предупреждение
    COMPLETED = auto()      # Завершено
    FAILED = auto()         # Провалено
    CANCELLED = auto()      # Отменено


# ═══════════════════════════════════════════════════════════════
# ПРИОРИТЕТ СОБЫТИЯ
# ═══════════════════════════════════════════════════════════════

class EventPriority(Enum):
    """Приоритет события"""
    LOW = auto()            # Низкий
    NORMAL = auto()         # Нормальный
    HIGH = auto()           # Высокий
    CRITICAL = auto()       # Критический
    LEGENDARY = auto()      # Легендарный
    
    @property
    def color(self) -> str:
        colors = {
            EventPriority.LOW: Colors.WHITE,
            EventPriority.NORMAL: Colors.GREEN,
            EventPriority.HIGH: Colors.YELLOW,
            EventPriority.CRITICAL: Colors.ORANGE,
            EventPriority.LEGENDARY: Colors.RED,
        }
        return colors.get(self, Colors.WHITE)
    
    @property
    def name_ru(self) -> str:
        names = {
            EventPriority.LOW: 'Низкий',
            EventPriority.NORMAL: 'Нормальный',
            EventPriority.HIGH: 'Высокий',
            EventPriority.CRITICAL: 'Критический',
            EventPriority.LEGENDARY: 'Легендарный',
        }
        return names.get(self, 'Неизвестно')


# ═══════════════════════════════════════════════════════════════
# КЛАСС СОБЫТИЯ
# ═══════════════════════════════════════════════════════════════

@dataclass
class WorldEvent:
    """
    Мировое событие
    
    Представляет одно событие в мире
    """
    event_id: str
    name: str
    name_ru: str
    event_type: EventType
    description: str = ""
    description_ru: str = ""
    priority: EventPriority = EventPriority.NORMAL
    
    # Время
    start_time: float = 0.0
    end_time: float = 0.0
    duration: int = 3600  # секунды
    cooldown: int = 86400  # секунды до следующего
    warning_time: int = 300  # предупреждение за сколько секунд
    
    # Локация
    location_ids: List[str] = field(default_factory=list)
    region_ids: List[str] = field(default_factory=list)
    
    # Участники
    min_players: int = 1
    max_players: int = 1000
    min_level: int = 1
    max_level: int = 100
    party_required: bool = False
    raid_required: bool = False
    
    # Цели
    objectives: List[Dict[str, Any]] = field(default_factory=list)
    boss_ids: List[str] = field(default_factory=list)
    enemy_ids: List[str] = field(default_factory=list)
    
    # Прогресс
    progress_current: int = 0
    progress_target: int = 100
    participants: Set[str] = field(default_factory=set)
    
    # Награды
    participation_reward: Dict[str, Any] = field(default_factory=dict)
    completion_reward: Dict[str, Any] = field(default_factory=dict)
    ranking_rewards: Dict[int, Dict[str, Any]] = field(default_factory=dict)
    
    # Статус
    status: EventStatus = EventStatus.SCHEDULED
    success: bool = False
    icon: str = "📅"
    color: str = Colors.WHITE
    
    # Повторение
    repeatable: bool = True
    repeat_pattern: str = "daily"  # daily, weekly, monthly
    schedule: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def is_active(self) -> bool:
        """Проверить активно ли событие"""
        return self.status == EventStatus.ACTIVE
    
    @property
    def time_remaining(self) -> float:
        """Оставшееся время"""
        if self.end_time <= 0:
            return 0.0
        return max(0.0, self.end_time - time.time())
    
    @property
    def time_until_start(self) -> float:
        """Время до начала"""
        if self.start_time <= 0:
            return 0.0
        return max(0.0, self.start_time - time.time())
    
    @property
    def progress_percent(self) -> float:
        """Процент прогресса"""
        if self.progress_target <= 0:
            return 0.0
        return min(100.0, (self.progress_current / self.progress_target) * 100)
    
    @property
    def participant_count(self) -> int:
        """Количество участников"""
        return len(self.participants)
    
    def start(self):
        """Начать событие"""
        self.status = EventStatus.ACTIVE
        self.start_time = time.time()
        self.end_time = self.start_time + self.duration
        self.progress_current = 0
        self.participants.clear()
    
    def end(self, success: bool = True):
        """
        Завершить событие
        
        Args:
            success: Успешно ли завершено
        """
        self.status = EventStatus.COMPLETED
        self.end_time = time.time()
        self.success = success
    
    def fail(self):
        """Провалить событие"""
        self.status = EventStatus.FAILED
        self.end_time = time.time()
        self.success = False
    
    def add_participant(self, player_id: str) -> bool:
        """
        Добавить участника
        
        Args:
            player_id: ID игрока
        
        Returns:
            True если успешно
        """
        if not self.is_active:
            return False
        
        if len(self.participants) >= self.max_players:
            return False
        
        self.participants.add(player_id)
        return True
    
    def remove_participant(self, player_id: str):
        """Удалить участника"""
        self.participants.discard(player_id)
    
    def update_progress(self, amount: int):
        """
        Обновить прогресс
        
        Args:
            amount: Количество
        """
        self.progress_current += amount
        
        if self.progress_current >= self.progress_target:
            self.end(success=True)
    
    def can_participate(self, player: Any) -> Tuple[bool, str]:
        """
        Проверить может ли игрок участвовать
        
        Args:
            player: Игрок
        
        Returns:
            (может ли, причина если нет)
        """
        if not self.is_active:
            return False, "Событие не активно"
        
        if hasattr(player, 'level'):
            if player.level < self.min_level:
                return False, f"Требуется уровень {self.min_level}"
            if player.level > self.max_level:
                return False, f"Максимальный уровень {self.max_level}"
        
        if self.party_required:
            if not hasattr(player, 'party') or not player.party:
                return False, "Требуется группа"
        
        if self.raid_required:
            if not hasattr(player, 'raid') or not player.raid:
                return False, "Требуется рейд"
        
        return True, ""
    
    def get_rewards(self, rank: int = 0) -> Dict[str, Any]:
        """
        Получить награды
        
        Args:
            rank: Место в рейтинге
        
        Returns:
            Награды
        """
        rewards = self.participation_reward.copy()
        
        if rank > 0 and rank in self.ranking_rewards:
            rewards.update(self.ranking_rewards[rank])
        
        if self.success:
            rewards.update(self.completion_reward)
        
        return rewards
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'event_id': self.event_id,
            'name': self.name,
            'name_ru': self.name_ru,
            'event_type': self.event_type.name,
            'status': self.status.name,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'duration': self.duration,
            'progress_current': self.progress_current,
            'progress_target': self.progress_target,
            'participants': list(self.participants),
            'success': self.success,
        }
    
    def __str__(self) -> str:
        status_icons = {
            EventStatus.SCHEDULED: "📅",
            EventStatus.ACTIVE: "🔴",
            EventStatus.WARNING: "⚠️",
            EventStatus.COMPLETED: "✓",
            EventStatus.FAILED: "✗",
        }
        
        icon = status_icons.get(self.status, "❓")
        color = self.priority.color
        
        time_str = ""
        if self.is_active:
            remaining = self.time_remaining
            if remaining > 3600:
                time_str = f"{int(remaining // 3600)}ч"
            elif remaining > 60:
                time_str = f"{int(remaining // 60)}м"
            else:
                time_str = f"{int(remaining)}с"
        
        return f"{color}{icon} {self.name_ru}{Colors.RESET} [{self.progress_percent:.0f}%] {time_str}"


# ═══════════════════════════════════════════════════════════════
# БАЗА ДАННЫХ СОБЫТИЙ
# ═══════════════════════════════════════════════════════════════

EVENT_DATABASE = {
    'goblin_invasion': {
        'event_id': 'goblin_invasion',
        'name': 'Goblin Invasion',
        'name_ru': 'Вторжение Гоблинов',
        'type': EventType.INVASION,
        'description': 'Goblins are attacking the starting zone!',
        'description_ru': 'Гоблины атакуют стартовую зону!',
        'priority': EventPriority.HIGH,
        'duration': 1800,
        'cooldown': 21600,
        'min_level': 1,
        'max_level': 20,
        'location_ids': ['starter_zone'],
        'enemy_ids': ['goblin', 'goblin_archer', 'goblin_boss'],
        'progress_target': 1000,
        'participation_reward': {'xp': 500, 'gold': 100},
        'completion_reward': {'xp': 2000, 'gold': 500, 'items': ['invasion_banner']},
        'icon': '⚔️',
    },
    'world_boss_dragon': {
        'event_id': 'world_boss_dragon',
        'name': 'World Boss: Ancient Dragon',
        'name_ru': 'Мировой Босс: Древний Дракон',
        'type': EventType.WORLD_BOSS,
        'description': 'An ancient dragon has awakened!',
        'description_ru': 'Древний дракон пробудился!',
        'priority': EventPriority.LEGENDARY,
        'duration': 3600,
        'cooldown': 604800,
        'min_level': 50,
        'max_level': 100,
        'boss_ids': ['ancient_dragon'],
        'raid_required': True,
        'progress_target': 1,
        'participation_reward': {'xp': 5000, 'gold': 1000},
        'completion_reward': {'xp': 20000, 'gold': 5000, 'items': ['dragon_scale']},
        'ranking_rewards': {
            1: {'items': ['dragon_slayer_title']},
            2: {'items': ['dragon_hunter_title']},
            3: {'items': ['dragon_bane_title']},
        },
        'icon': '🐉',
    },
    'winter_festival': {
        'event_id': 'winter_festival',
        'name': 'Winter Festival',
        'name_ru': 'Зимний Фестиваль',
        'type': EventType.HOLIDAY,
        'description': 'Celebrate the winter season!',
        'description_ru': 'Отпразднуйте зимний сезон!',
        'priority': EventPriority.NORMAL,
        'duration': 604800,
        'cooldown': 31536000,
        'min_level': 1,
        'max_level': 100,
        'progress_target': 100,
        'participation_reward': {'xp': 100, 'gold': 50},
        'completion_reward': {'items': ['winter_mount']},
        'icon': '❄️',
    },
}


# ═══════════════════════════════════════════════════════════════
# МЕНЕДЖЕР СОБЫТИЙ
# ═══════════════════════════════════════════════════════════════

class EventManager:
    """
    Менеджер событий
    
    Управляет всеми мировыми событиями
    """
    
    def __init__(self):
        """Инициализация менеджера"""
        self.events: Dict[str, WorldEvent] = {}
        self.active_events: Dict[str, WorldEvent] = {}
        self.completed_events: Dict[str, WorldEvent] = {}
        self.event_history: List[Dict] = []
        
        self.logger = GameLogger.get_instance()
        self.randomizer = Randomizer.get_instance()
        
        self._initialize_events()
        
        self.logger.info("EventManager инициализирован", "WORLD")
    
    def _initialize_events(self):
        """Инициализировать события"""
        for event_id, event_data in EVENT_DATABASE.items():
            event = WorldEvent(
                event_id=event_id,
                name=event_data.get('name', 'Unknown'),
                name_ru=event_data.get('name_ru', 'Неизвестно'),
                event_type=event_data.get('type', EventType.SPECIAL),
                description=event_data.get('description', ''),
                description_ru=event_data.get('description_ru', ''),
                priority=event_data.get('priority', EventPriority.NORMAL),
                duration=event_data.get('duration', 3600),
                cooldown=event_data.get('cooldown', 86400),
                warning_time=event_data.get('warning_time', 300),
                min_level=event_data.get('min_level', 1),
                max_level=event_data.get('max_level', 100),
                location_ids=event_data.get('location_ids', []),
                region_ids=event_data.get('region_ids', []),
                boss_ids=event_data.get('boss_ids', []),
                enemy_ids=event_data.get('enemy_ids', []),
                progress_target=event_data.get('progress_target', 100),
                participation_reward=event_data.get('participation_reward', {}),
                completion_reward=event_data.get('completion_reward', {}),
                ranking_rewards=event_data.get('ranking_rewards', {}),
                repeatable=event_data.get('repeatable', True),
                icon=event_data.get('icon', '📅'),
            )
            
            self.events[event_id] = event
        
        self.logger.info(f"Инициализировано {len(self.events)} событий", "WORLD")
    
    def get_event(self, event_id: str) -> Optional[WorldEvent]:
        """Получить событие по ID"""
        return self.events.get(event_id)
    
    def get_active_events(self) -> List[WorldEvent]:
        """Получить активные события"""
        return list(self.active_events.values())
    
    def get_available_events(self) -> List[WorldEvent]:
        """Получить доступные события"""
        return [e for e in self.events.values() if e.status == EventStatus.SCHEDULED]
    
    def start_event(self, event_id: str) -> bool:
        """
        Начать событие
        
        Args:
            event_id: ID события
        
        Returns:
            True если успешно
        """
        event = self.get_event(event_id)
        
        if not event:
            return False
        
        if event.is_active:
            return False
        
        event.start()
        self.active_events[event_id] = event
        
        self.logger.info(f"Событие начато: {event.name_ru}", "WORLD")
        return True
    
    def end_event(self, event_id: str, success: bool = True) -> bool:
        """
        Завершить событие
        
        Args:
            event_id: ID события
            success: Успешно ли
        
        Returns:
            True если успешно
        """
        if event_id not in self.active_events:
            return False
        
        event = self.active_events[event_id]
        event.end(success)
        
        del self.active_events[event_id]
        self.completed_events[event_id] = event
        
        # История
        self.event_history.append({
            'event_id': event_id,
            'success': success,
            'participants': event.participant_count,
            'end_time': time.time(),
        })
        
        self.logger.info(f"Событие завершено: {event.name_ru} ({'успех' if success else 'провал'})", "WORLD")
        return True
    
    def join_event(self, event_id: str, player: Any) -> Tuple[bool, str]:
        """
        Присоединиться к событию
        
        Args:
            event_id: ID события
            player: Игрок
        
        Returns:
            (успех, причина если нет)
        """
        event = self.get_event(event_id)
        
        if not event:
            return False, "Событие не найдено"
        
        if not event.is_active:
            return False, "Событие не активно"
        
        can_participate, reason = event.can_participate(player)
        if not can_participate:
            return False, reason
        
        success = event.add_participant(player.id if hasattr(player, 'id') else str(id(player)))
        
        if success:
            self.logger.info(f"Игрок присоединился к событию: {event.name_ru}", "WORLD")
            return True, ""
        
        return False, "Не удалось присоединиться"
    
    def leave_event(self, event_id: str, player: Any):
        """
        Покинуть событие
        
        Args:
            event_id: ID события
            player: Игрок
        """
        event = self.get_event(event_id)
        
        if event and event.is_active:
            player_id = player.id if hasattr(player, 'id') else str(id(player))
            event.remove_participant(player_id)
    
    def update_event_progress(self, event_id: str, amount: int):
        """
        Обновить прогресс события
        
        Args:
            event_id: ID события
            amount: Количество
        """
        event = self.get_event(event_id)
        
        if event and event.is_active:
            event.update_progress(amount)
            
            if event.progress_current >= event.progress_target:
                self.end_event(event_id, success=True)
    
    def check_event_timers(self):
        """Проверить таймеры событий"""
        current_time = time.time()
        
        # Проверка активных событий
        for event_id in list(self.active_events.keys()):
            event = self.active_events[event_id]
            
            if event.time_remaining <= 0:
                # Время вышло
                if event.progress_current >= event.progress_target:
                    self.end_event(event_id, success=True)
                else:
                    self.end_event(event_id, success=False)
            
            elif event.time_remaining <= event.warning_time:
                # Предупреждение
                event.status = EventStatus.WARNING
        
        # Проверка запланированных событий
        for event in self.events.values():
            if event.status == EventStatus.SCHEDULED:
                if event.time_until_start <= 0:
                    self.start_event(event.event_id)
    
    def get_event_rewards(self, event_id: str, player: Any, rank: int = 0) -> Dict[str, Any]:
        """
        Получить награды события
        
        Args:
            event_id: ID события
            player: Игрок
            rank: Место в рейтинге
        
        Returns:
            Награды
        """
        event = self.get_event(event_id)
        
        if not event:
            return {}
        
        player_id = player.id if hasattr(player, 'id') else str(id(player))
        
        if player_id not in event.participants:
            return {}
        
        return event.get_rewards(rank)
    
    def get_statistics(self) -> Dict:
        """Получить статистику"""
        return {
            'total_events': len(self.events),
            'active_events': len(self.active_events),
            'completed_events': len(self.completed_events),
            'total_history': len(self.event_history),
        }
    
    def print_events(self, show_all: bool = False):
        """Вывести события"""
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' МИРОВЫЕ СОБЫТИЯ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        events = self.events.values()
        if not show_all:
            events = [e for e in events if e.is_active or e.status == EventStatus.SCHEDULED]
        
        for event in events:
            print(f"  {event}")
            print(f"     Тип: {event.event_type.name}")
            print(f"     Приоритет: {event.priority.color}{event.priority.name_ru}{Colors.RESET}")
            
            if event.is_active:
                print(f"     Участники: {event.participant_count}/{event.max_players}")
                print(f"     Прогресс: {event.progress_current}/{event.progress_target}")
            
            print()
        
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'events': {eid: e.to_dict() for eid, e in self.events.items()},
            'active_events': list(self.active_events.keys()),
            'completed_events': list(self.completed_events.keys()),
            'event_history': self.event_history[-50:],
        }
    
    def from_dict(self, data: Dict):
        """Десериализовать"""
        for event_id, event_data in data.get('events', {}).items():
            if event_id in self.events:
                event = self.events[event_id]
                event.status = EventStatus[event_data.get('status', 'SCHEDULED')]
                event.start_time = event_data.get('start_time', 0.0)
                event.end_time = event_data.get('end_time', 0.0)
                event.progress_current = event_data.get('progress_current', 0)
                event.participants = set(event_data.get('participants', []))
                event.success = event_data.get('success', False)
        
        for event_id in data.get('active_events', []):
            if event_id in self.events:
                self.active_events[event_id] = self.events[event_id]
        
        for event_id in data.get('completed_events', []):
            if event_id in self.events:
                self.completed_events[event_id] = self.events[event_id]
        
        self.event_history = data.get('event_history', [])


# ═══════════════════════════════════════════════════════════════
# ТЕСТИРОВАНИЕ
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    from ui.colors import Colors, bold, colorize
    from entities.unit import Unit, UnitType
    
    print("\n" + "=" * 70)
    print(bold(colorize("📅 WORLD EVENTS TEST", Colors.CYAN)))
    print("=" * 70 + "\n")
    
    # Менеджер событий
    event_manager = EventManager()
    
    print(f"{Colors.GREEN}✓ EventManager создан{Colors.RESET}")
    print(f"  Событий: {len(event_manager.events)}\n")
    
    # Вывод событий
    print(f"{Colors.YELLOW}Доступные события:{Colors.RESET}")
    event_manager.print_events()
    
    # Создание игрока
    player = Unit("Тестовый Игрок", UnitType.HERO, level=50)
    player.id = "test_player_1"
    
    # Начало события
    print(f"{Colors.YELLOW}Тест события:{Colors.RESET}\n")
    
    event_manager.start_event('goblin_invasion')
    
    event = event_manager.get_event('goblin_invasion')
    if event:
        print(f"  Событие: {event.name_ru}")
        print(f"  Статус: {event.status.name}")
        print(f"  Длительность: {event.duration} сек")
        
        # Присоединение
        success, reason = event_manager.join_event('goblin_invasion', player)
        print(f"\n  Присоединение: {'✓' if success else '✗'} {reason}")
        
        # Обновление прогресса
        event_manager.update_event_progress('goblin_invasion', 100)
        print(f"  Прогресс: {event.progress_current}/{event.progress_target}")
    
    # Статистика
    print(f"\n{Colors.YELLOW}Статистика:{Colors.RESET}")
    stats = event_manager.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print(f"\n{Colors.GREEN}✓ EVENTS TEST COMPLETE!{Colors.RESET}\n")