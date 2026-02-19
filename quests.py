# world/quests.py
"""
Система квестов и заданий
Цепочки квестов, награды, условия
"""

import time
from typing import Any, Dict, List, Optional, Tuple, Set, Callable
from enum import Enum, auto
from dataclasses import dataclass, field

from config import CONFIG
from utils.logger import GameLogger
from utils.randomizers import Randomizer
from ui.colors import Colors, bold, colorize


# ═══════════════════════════════════════════════════════════════
# ТИПЫ КВЕСТОВ
# ═══════════════════════════════════════════════════════════════

class QuestType(Enum):
    """Типы квестов"""
    MAIN = auto()
    SIDE = auto()
    DAILY = auto()
    WEEKLY = auto()
    MONTHLY = auto()
    SEASONAL = auto()
    EVENT = auto()
    ACHIEVEMENT = auto()
    HIDDEN = auto()
    LEGENDARY = auto()


# ═══════════════════════════════════════════════════════════════
# СТАТУС КВЕСТА
# ═══════════════════════════════════════════════════════════════

class QuestStatus(Enum):
    """Статус квеста"""
    AVAILABLE = auto()
    ACTIVE = auto()
    IN_PROGRESS = auto()
    COMPLETED = auto()
    FAILED = auto()
    ABANDONED = auto()
    EXPIRED = auto()


# ═══════════════════════════════════════════════════════════════
# ТИПЫ ЦЕЛЕЙ
# ═══════════════════════════════════════════════════════════════

class ObjectiveType(Enum):
    """Типы целей квеста"""
    KILL = auto()
    COLLECT = auto()
    DELIVER = auto()
    TALK = auto()
    EXPLORE = auto()
    DEFEND = auto()
    ESCORT = auto()
    SURVIVE = auto()
    COMPLETE_DUNGEON = auto()
    DEFEAT_BOSS = auto()
    REACH_LEVEL = auto()
    LEARN_SKILL = auto()
    CRAFT_ITEM = auto()
    WIN_PVP = auto()


# ═══════════════════════════════════════════════════════════════
# ЦЕЛЬ КВЕСТА
# ═══════════════════════════════════════════════════════════════

@dataclass
class QuestObjective:
    """Цель квеста"""
    objective_id: str
    name: str
    name_ru: str
    objective_type: ObjectiveType
    description: str = ""
    description_ru: str = ""
    target_value: int = 1
    current_value: int = 0
    completed: bool = False
    optional: bool = False
    target_ids: List[str] = field(default_factory=list)
    item_ids: List[str] = field(default_factory=list)
    location_ids: List[str] = field(default_factory=list)
    npc_ids: List[str] = field(default_factory=list)
    
    @property
    def progress_percent(self) -> float:
        if self.target_value <= 0:
            return 100.0 if self.completed else 0.0
        return min(100.0, (self.current_value / self.target_value) * 100)
    
    def update(self, value: int = 1) -> bool:
        if self.completed:
            return False
        
        self.current_value += value
        
        if self.current_value >= self.target_value:
            self.complete()
            return True
        
        return False
    
    def complete(self):
        self.completed = True
        self.current_value = self.target_value
    
    def reset(self):
        self.current_value = 0
        self.completed = False
    
    def to_dict(self) -> Dict:
        return {
            'objective_id': self.objective_id,
            'name': self.name,
            'name_ru': self.name_ru,
            'objective_type': self.objective_type.name,
            'target_value': self.target_value,
            'current_value': self.current_value,
            'completed': self.completed,
            'optional': self.optional,
        }


# ═══════════════════════════════════════════════════════════════
# КЛАСС КВЕСТА
# ═══════════════════════════════════════════════════════════════

@dataclass
class Quest:
    """Квест"""
    quest_id: str
    name: str
    name_ru: str
    quest_type: QuestType
    description: str = ""
    description_ru: str = ""
    start_npc: str = ""
    end_npc: str = ""
    start_location: str = ""
    end_location: str = ""
    
    # Требования
    min_level: int = 1
    max_level: int = 100
    required_quest_ids: List[str] = field(default_factory=list)
    required_class: List[str] = field(default_factory=list)
    required_faction: str = ""
    required_reputation: Dict[str, int] = field(default_factory=dict)
    
    # Цели
    objectives: List[QuestObjective] = field(default_factory=list)
    
    # Награды
    xp_reward: int = 0
    gold_reward: int = 0
    item_rewards: List[str] = field(default_factory=list)
    reputation_rewards: Dict[str, int] = field(default_factory=dict)
    skill_points: int = 0
    talent_points: int = 0
    
    # Ограничения
    time_limit: int = 0
    max_party_size: int = 0
    repeatable: bool = False
    repeat_delay: int = 0
    daily_limit: int = 0
    weekly_limit: int = 0
    
    # Статус
    status: QuestStatus = QuestStatus.AVAILABLE
    difficulty: int = 1
    priority: int = 0
    hidden: bool = False
    
    # Прогресс
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    failed_at: Optional[float] = None
    times_completed: int = 0
    
    # Система
    icon: str = "📜"
    color: str = Colors.WHITE
    
    @property
    def is_available(self) -> bool:
        return self.status == QuestStatus.AVAILABLE
    
    @property
    def is_active(self) -> bool:
        return self.status in [QuestStatus.ACTIVE, QuestStatus.IN_PROGRESS]
    
    @property
    def is_completed(self) -> bool:
        return self.status == QuestStatus.COMPLETED
    
    @property
    def is_repeatable(self) -> bool:
        return self.repeatable
    
    @property
    def completion_percent(self) -> float:
        if not self.objectives:
            return 0.0
        
        completed = sum(1 for obj in self.objectives if obj.completed)
        return (completed / len(self.objectives)) * 100
    
    @property
    def all_objectives_completed(self) -> bool:
        return all(obj.completed for obj in self.objectives)
    
    def can_start(self, player: Any) -> Tuple[bool, str]:
        if hasattr(player, 'level'):
            if player.level < self.min_level:
                return False, f"Требуется уровень {self.min_level}"
            if player.level > self.max_level:
                return False, f"Максимальный уровень {self.max_level}"
        
        if self.required_quest_ids:
            if hasattr(player, 'quests'):
                for quest_id in self.required_quest_ids:
                    if not player.quests.is_quest_completed(quest_id):
                        return False, f"Требуется завершить квест: {quest_id}"
        
        if self.required_class:
            if hasattr(player, 'hero_class'):
                if player.hero_class.name not in self.required_class:
                    return False, f"Требуется класс: {', '.join(self.required_class)}"
        
        return True, ""
    
    def start(self, player: Any) -> bool:
        can_start, reason = self.can_start(player)
        if not can_start:
            return False
        
        self.status = QuestStatus.ACTIVE
        self.started_at = time.time()
        
        for objective in self.objectives:
            objective.reset()
        
        return True
    
    def update_objective(self, objective_id: str, value: int = 1) -> Tuple[bool, bool]:
        if not self.is_active:
            return False, False
        
        for objective in self.objectives:
            if objective.objective_id == objective_id:
                objective.update(value)
                
                if self.all_objectives_completed:
                    self.status = QuestStatus.COMPLETED
                    self.completed_at = time.time()
                    return True, True
                
                return True, False
        
        return False, False
    
    def complete(self, player: Any) -> Tuple[bool, Dict[str, Any]]:
        if not self.is_completed:
            return False, {}
        
        self.times_completed += 1
        
        rewards = {
            'xp': self.xp_reward,
            'gold': self.gold_reward,
            'items': self.item_rewards.copy(),
            'reputation': self.reputation_rewards.copy(),
            'skill_points': self.skill_points,
            'talent_points': self.talent_points,
        }
        
        if hasattr(player, 'gain_xp'):
            player.gain_xp(self.xp_reward, source='quest')
        if hasattr(player, 'gold'):
            player.gold += self.gold_reward
        
        self.status = QuestStatus.COMPLETED
        self.completed_at = time.time()
        
        return True, rewards
    
    def abandon(self):
        self.status = QuestStatus.ABANDONED
        self.failed_at = time.time()
        
        for objective in self.objectives:
            objective.reset()
    
    def fail(self, reason: str = ""):
        self.status = QuestStatus.FAILED
        self.failed_at = time.time()
    
    def reset_for_repeat(self):
        if not self.repeatable:
            return
        
        self.status = QuestStatus.AVAILABLE
        self.started_at = None
        self.completed_at = None
        
        for objective in self.objectives:
            objective.reset()
    
    def to_dict(self) -> Dict:
        return {
            'quest_id': self.quest_id,
            'name': self.name,
            'name_ru': self.name_ru,
            'quest_type': self.quest_type.name,
            'status': self.status.name,
            'min_level': self.min_level,
            'max_level': self.max_level,
            'objectives': [obj.to_dict() for obj in self.objectives],
            'xp_reward': self.xp_reward,
            'gold_reward': self.gold_reward,
            'started_at': self.started_at,
            'completed_at': self.completed_at,
            'times_completed': self.times_completed,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Quest':
        quest = cls(
            quest_id=data.get('quest_id', 'unknown'),
            name=data.get('name', 'Unknown'),
            name_ru=data.get('name_ru', 'Неизвестно'),
            quest_type=QuestType[data.get('quest_type', 'SIDE')],
            description=data.get('description', ''),
            description_ru=data.get('description_ru', ''),
            min_level=data.get('min_level', 1),
            max_level=data.get('max_level', 100),
            xp_reward=data.get('xp_reward', 0),
            gold_reward=data.get('gold_reward', 0),
        )
        
        quest.status = QuestStatus[data.get('status', 'AVAILABLE')]
        quest.started_at = data.get('started_at')
        quest.completed_at = data.get('completed_at')
        quest.times_completed = data.get('times_completed', 0)
        
        for obj_data in data.get('objectives', []):
            # Правильная обработка типа цели
            objective_type_raw = obj_data.get('objective_type', 'KILL')
            if isinstance(objective_type_raw, str):
                objective_type = ObjectiveType[objective_type_raw]
            else:
                objective_type = objective_type_raw
            
            objective = QuestObjective(
                objective_id=obj_data.get('objective_id', ''),
                name=obj_data.get('name', ''),
                name_ru=obj_data.get('name_ru', ''),
                objective_type=objective_type,
                target_value=obj_data.get('target_value', 1),
                current_value=obj_data.get('current_value', 0),
                completed=obj_data.get('completed', False),
            )
            quest.objectives.append(objective)
        
        return quest
    
    def __str__(self) -> str:
        status_icons = {
            QuestStatus.AVAILABLE: "📋",
            QuestStatus.ACTIVE: "📝",
            QuestStatus.IN_PROGRESS: "⏳",
            QuestStatus.COMPLETED: "✓",
            QuestStatus.FAILED: "✗",
            QuestStatus.ABANDONED: "🗑️",
        }
        
        icon = status_icons.get(self.status, "❓")
        color = self.color
        
        return f"{color}{icon} {self.name_ru}{Colors.RESET} [{self.completion_percent:.0f}%]"


# ═══════════════════════════════════════════════════════════════
# БАЗА ДАННЫХ КВЕСТОВ
# ═══════════════════════════════════════════════════════════════

QUEST_DATABASE = {
    'first_steps': {
        'quest_id': 'first_steps',
        'name': 'First Steps',
        'name_ru': 'Первые Шаги',
        'type': QuestType.MAIN,
        'description': 'Learn the basics of the game',
        'description_ru': 'Изучите основы игры',
        'min_level': 1,
        'max_level': 10,
        'start_npc': 'guide_npc',
        'end_npc': 'guide_npc',
        'objectives': [
            {
                'objective_id': 'talk_to_guide',
                'name': 'Talk to Guide',
                'name_ru': 'Поговорить с проводником',
                'type': 'TALK',  # ← ИСПРАВЛЕНО: строка вместо enum
                'target_value': 1,
            },
            {
                'objective_id': 'kill_slimes',
                'name': 'Kill Slimes',
                'name_ru': 'Убить слизней',
                'type': 'KILL',  # ← ИСПРАВЛЕНО: строка вместо enum
                'target_value': 5,
            },
        ],
        'rewards': {
            'xp': 500,
            'gold': 100,
            'items': ['starter_sword'],
        },
        'icon': '📜',
    },
    'goblin_threat': {
        'quest_id': 'goblin_threat',
        'name': 'Goblin Threat',
        'name_ru': 'Угроза Гоблинов',
        'type': QuestType.SIDE,
        'description': 'Deal with the goblin menace',
        'description_ru': 'Разберитесь с угрозой гоблинов',
        'min_level': 5,
        'max_level': 15,
        'start_npc': 'village_guard',
        'end_npc': 'village_elder',
        'objectives': [
            {
                'objective_id': 'kill_goblins',
                'name': 'Kill Goblins',
                'name_ru': 'Убить гоблинов',
                'type': 'KILL',
                'target_value': 10,
            },
            {
                'objective_id': 'collect_supplies',
                'name': 'Collect Supplies',
                'name_ru': 'Собрать припасы',
                'type': 'COLLECT',
                'target_value': 5,
            },
        ],
        'rewards': {
            'xp': 1000,
            'gold': 250,
            'items': ['leather_armor'],
        },
        'icon': '⚔️',
    },
    'daily_training': {
        'quest_id': 'daily_training',
        'name': 'Daily Training',
        'name_ru': 'Ежедневная Тренировка',
        'type': QuestType.DAILY,
        'description': 'Complete daily training exercises',
        'description_ru': 'Выполните ежедневные тренировочные упражнения',
        'min_level': 10,
        'max_level': 100,
        'repeatable': True,
        'repeat_delay': 86400,
        'daily_limit': 1,
        'objectives': [
            {
                'objective_id': 'kill_training_dummies',
                'name': 'Kill Training Dummies',
                'name_ru': 'Убить тренировочные манекены',
                'type': 'KILL',
                'target_value': 20,
            },
        ],
        'rewards': {
            'xp': 500,
            'gold': 100,
        },
        'icon': '🎯',
    },
}


# ═══════════════════════════════════════════════════════════════
# МЕНЕДЖЕР КВЕСТОВ
# ═══════════════════════════════════════════════════════════════

class QuestManager:
    """Менеджер квестов"""
    
    def __init__(self, player: Any):
        """Инициализация менеджера"""
        self.player = player
        self.quests: Dict[str, Quest] = {}
        self.active_quests: Dict[str, Quest] = {}
        self.completed_quests: Dict[str, Quest] = {}
        
        self.quest_chains: Dict[str, List[str]] = {}
        
        self.logger = GameLogger.get_instance()
        self.randomizer = Randomizer.get_instance()
        
        self._initialize_quests()
        
        self.logger.info(f"QuestManager инициализирован для {player.name if hasattr(player, 'name') else 'Player'}", "WORLD")
    
    def _initialize_quests(self):
        """Инициализировать квесты"""
        for quest_id, quest_data in QUEST_DATABASE.items():
            quest = Quest(
                quest_id=quest_id,
                name=quest_data.get('name', 'Unknown'),
                name_ru=quest_data.get('name_ru', 'Неизвестно'),
                quest_type=quest_data.get('type', QuestType.SIDE),
                description=quest_data.get('description', ''),
                description_ru=quest_data.get('description_ru', ''),
                min_level=quest_data.get('min_level', 1),
                max_level=quest_data.get('max_level', 100),
                start_npc=quest_data.get('start_npc', ''),
                end_npc=quest_data.get('end_npc', ''),
                xp_reward=quest_data.get('rewards', {}).get('xp', 0),
                gold_reward=quest_data.get('rewards', {}).get('gold', 0),
                item_rewards=quest_data.get('rewards', {}).get('items', []),
                repeatable=quest_data.get('repeatable', False),
                repeat_delay=quest_data.get('repeat_delay', 0),
                icon=quest_data.get('icon', '📜'),
            )
            
            # Добавление целей с правильной обработкой типов
            for obj_data in quest_data.get('objectives', []):
                # Правильная обработка типа цели (строка или enum)
                objective_type_raw = obj_data.get('type', 'KILL')
                if isinstance(objective_type_raw, ObjectiveType):
                    objective_type = objective_type_raw
                else:
                    objective_type = ObjectiveType[objective_type_raw]
                
                objective = QuestObjective(
                    objective_id=obj_data.get('objective_id', ''),
                    name=obj_data.get('name', ''),
                    name_ru=obj_data.get('name_ru', ''),
                    objective_type=objective_type,
                    target_value=obj_data.get('target_value', 1),
                    target_ids=obj_data.get('target_ids', []),
                    item_ids=obj_data.get('item_ids', []),
                )
                quest.objectives.append(objective)
            
            self.quests[quest_id] = quest
        
        self.logger.info(f"Инициализировано {len(self.quests)} квестов", "WORLD")
    
    def get_quest(self, quest_id: str) -> Optional[Quest]:
        """Получить квест по ID"""
        return self.quests.get(quest_id)
    
    def is_quest_completed(self, quest_id: str) -> bool:
        """Проверить завершен ли квест"""
        if quest_id in self.completed_quests:
            return True
        quest = self.get_quest(quest_id)
        return quest and quest.is_completed
    
    def get_available_quests(self) -> List[Quest]:
        """Получить доступные квесты"""
        return [q for q in self.quests.values() if q.is_available]
    
    def get_active_quests(self) -> List[Quest]:
        """Получить активные квесты"""
        return list(self.active_quests.values())
    
    def accept_quest(self, quest_id: str) -> Tuple[bool, str]:
        """Принять квест"""
        quest = self.get_quest(quest_id)
        
        if not quest:
            return False, "Квест не найден"
        
        if quest.is_active:
            return False, "Квест уже активен"
        
        if quest.is_completed and not quest.is_repeatable:
            return False, "Квест уже завершен"
        
        can_start, reason = quest.can_start(self.player)
        if not can_start:
            return False, reason
        
        success = quest.start(self.player)
        
        if success:
            self.active_quests[quest_id] = quest
            quest.status = QuestStatus.ACTIVE
            
            self.logger.info(f"Принят квест: {quest.name_ru}", "WORLD")
            return True, ""
        
        return False, "Не удалось принять квест"
    
    def abandon_quest(self, quest_id: str) -> bool:
        """Покинуть квест"""
        if quest_id not in self.active_quests:
            return False
        
        quest = self.active_quests[quest_id]
        quest.abandon()
        
        del self.active_quests[quest_id]
        
        self.logger.info(f"Покинут квест: {quest.name_ru}", "WORLD")
        return True
    
    def update_quest_objective(self, 
                               objective_type: ObjectiveType,
                               target_id: str = "",
                               value: int = 1) -> List[str]:
        """Обновить цели квеста"""
        updated_quests = []
        
        for quest_id, quest in self.active_quests.items():
            for objective in quest.objectives:
                if objective.objective_type == objective_type:
                    if target_id and objective.target_ids:
                        if target_id not in objective.target_ids:
                            continue
                    
                    success, all_completed = quest.update_objective(objective.objective_id, value)
                    
                    if success:
                        updated_quests.append(quest_id)
                        
                        self.logger.info(f"Обновлена цель квеста {quest.name_ru}: {objective.name_ru}", "WORLD")
        
        return updated_quests
    
    def complete_quest(self, quest_id: str) -> Tuple[bool, Dict[str, Any]]:
        """Завершить квест"""
        if quest_id not in self.active_quests:
            return False, {}
        
        quest = self.active_quests[quest_id]
        
        if not quest.all_objectives_completed:
            return False, {"reason": "Не все цели выполнены"}
        
        success, rewards = quest.complete(self.player)
        
        if success:
            del self.active_quests[quest_id]
            self.completed_quests[quest_id] = quest
            
            if quest.is_repeatable:
                quest.reset_for_repeat()
            
            self.logger.info(f"Завершен квест: {quest.name_ru}", "WORLD")
        
        return success, rewards
    
    def get_quest_progress(self, quest_id: str) -> float:
        """Получить прогресс квеста"""
        quest = self.get_quest(quest_id)
        if quest:
            return quest.completion_percent
        return 0.0
    
    def get_statistics(self) -> Dict:
        """Получить статистику"""
        return {
            'total_quests': len(self.quests),
            'active_quests': len(self.active_quests),
            'completed_quests': len(self.completed_quests),
            'available_quests': len(self.get_available_quests()),
        }
    
    def print_quests(self, status: QuestStatus = None):
        """Вывести квесты"""
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' КВЕСТЫ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        quests = self.quests.values()
        if status:
            quests = [q for q in quests if q.status == status]
        
        for quest in quests:
            print(f"  {quest}")
            
            if quest.objectives:
                for obj in quest.objectives:
                    status_icon = "✓" if obj.completed else "○"
                    optional = " (опционально)" if obj.optional else ""
                    print(f"    {status_icon} {obj.name_ru}: {obj.current_value}/{obj.target_value}{optional}")
            
            print()
        
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'quests': {qid: q.to_dict() for qid, q in self.quests.items()},
            'active_quests': list(self.active_quests.keys()),
            'completed_quests': list(self.completed_quests.keys()),
        }
    
    def from_dict(self, data: Dict):
        """Десериализовать"""
        for quest_id, quest_data in data.get('quests', {}).items():
            if quest_id in self.quests:
                quest = Quest.from_dict(quest_data)
                self.quests[quest_id] = quest
        
        for quest_id in data.get('active_quests', []):
            if quest_id in self.quests:
                self.active_quests[quest_id] = self.quests[quest_id]
        
        for quest_id in data.get('completed_quests', []):
            if quest_id in self.quests:
                self.completed_quests[quest_id] = self.quests[quest_id]


# ═══════════════════════════════════════════════════════════════
# ТЕСТИРОВАНИЕ
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    from ui.colors import Colors, bold, colorize
    from entities.unit import Unit, UnitType
    
    print("\n" + "=" * 70)
    print(bold(colorize("📜 QUEST SYSTEM TEST", Colors.CYAN)))
    print("=" * 70 + "\n")
    
    player = Unit("Тестовый Игрок", UnitType.HERO, level=10)
    quest_manager = QuestManager(player)
    
    print(f"{Colors.GREEN}✓ QuestManager создан{Colors.RESET}")
    print(f"  Квестов: {len(quest_manager.quests)}\n")
    
    success, reason = quest_manager.accept_quest('first_steps')
    print(f"  Принятие квеста: {'✓' if success else '✗'} {reason}")
    
    success, reason = quest_manager.accept_quest('goblin_threat')
    print(f"  Угроза Гоблинов: {'✓' if success else '✗'} {reason}")
    
    updated = quest_manager.update_quest_objective(ObjectiveType.KILL, 'slime', 3)
    print(f"\n  Обновление цели: {len(updated)} квестов")
    
    print(f"\n{Colors.YELLOW}Статистика:{Colors.RESET}")
    stats = quest_manager.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print(f"\n{Colors.YELLOW}Активные квесты:{Colors.RESET}")
    quest_manager.print_quests(QuestStatus.ACTIVE)
    
    print(f"\n{Colors.GREEN}✓ QUEST TEST COMPLETE!{Colors.RESET}\n")