# world/factions.py
"""
Система фракций
Репутация, отношения, альянсы

Функционал:
- Фракции и гильдии
- Репутация с фракциями
- Отношения между фракциями
- Награды за репутацию
- Ранги фракций
- PvP фракции
- Торговля между фракциями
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
# ОТНОШЕНИЯ ФРАКЦИЙ
# ═══════════════════════════════════════════════════════════════

class FactionRelation(Enum):
    """Отношения фракций"""
    ALLIED = auto()         # Союзники
    FRIENDLY = auto()       # Дружелюбные
    NEUTRAL = auto()        # Нейтральные
    UNFRIENDLY = auto()     # Недружелюбные
    HOSTILE = auto()        # Враждебные
    AT_WAR = auto()         # Война
    
    @property
    def name_ru(self) -> str:
        names = {
            FactionRelation.ALLIED: 'Союзники',
            FactionRelation.FRIENDLY: 'Дружелюбные',
            FactionRelation.NEUTRAL: 'Нейтральные',
            FactionRelation.UNFRIENDLY: 'Недружелюбные',
            FactionRelation.HOSTILE: 'Враждебные',
            FactionRelation.AT_WAR: 'Война',
        }
        return names.get(self, 'Неизвестно')
    
    @property
    def color(self) -> str:
        colors = {
            FactionRelation.ALLIED: Colors.GREEN,
            FactionRelation.FRIENDLY: Colors.LIME if hasattr(Colors, 'LIME') else Colors.GREEN,
            FactionRelation.NEUTRAL: Colors.YELLOW,
            FactionRelation.UNFRIENDLY: Colors.ORANGE,
            FactionRelation.HOSTILE: Colors.RED,
            FactionRelation.AT_WAR: Colors.DIM if hasattr(Colors, 'DIM') else Colors.WHITE,
        }
        return colors.get(self, Colors.WHITE)


# ═══════════════════════════════════════════════════════════════
# РАНГИ ФРАКЦИИ
# ═══════════════════════════════════════════════════════════════

class FactionRank(Enum):
    """Ранги фракции"""
    HATED = auto()          # Презираемый (-10000 to -3000)
    HOSTILE = auto()        # Враждебный (-3000 to -1000)
    UNFRIENDLY = auto()     # Недружелюбный (-1000 to 0)
    NEUTRAL = auto()        # Нейтральный (0 to 3000)
    FRIENDLY = auto()       # Дружелюбный (3000 to 9000)
    HONORED = auto()        # Почитаемый (9000 to 21000)
    REVERED = auto()        # Уважаемый (21000 to 42000)
    EXALTED = auto()        # Превознесенный (42000+)
    
    @property
    def name_ru(self) -> str:
        names = {
            FactionRank.HATED: 'Презираемый',
            FactionRank.HOSTILE: 'Враждебный',
            FactionRank.UNFRIENDLY: 'Недружелюбный',
            FactionRank.NEUTRAL: 'Нейтральный',
            FactionRank.FRIENDLY: 'Дружелюбный',
            FactionRank.HONORED: 'Почитаемый',
            FactionRank.REVERED: 'Уважаемый',
            FactionRank.EXALTED: 'Превознесенный',
        }
        return names.get(self, 'Неизвестно')
    
    @property
    def min_reputation(self) -> int:
        values = {
            FactionRank.HATED: -10000,
            FactionRank.HOSTILE: -3000,
            FactionRank.UNFRIENDLY: -1000,
            FactionRank.NEUTRAL: 0,
            FactionRank.FRIENDLY: 3000,
            FactionRank.HONORED: 9000,
            FactionRank.REVERED: 21000,
            FactionRank.EXALTED: 42000,
        }
        return values.get(self, 0)
    
    @property
    def max_reputation(self) -> int:
        values = {
            FactionRank.HATED: -3000,
            FactionRank.HOSTILE: -1000,
            FactionRank.UNFRIENDLY: 0,
            FactionRank.NEUTRAL: 3000,
            FactionRank.FRIENDLY: 9000,
            FactionRank.HONORED: 21000,
            FactionRank.REVERED: 42000,
            FactionRank.EXALTED: 99999,
        }
        return values.get(self, 0)
    
    @property
    def discount_percent(self) -> float:
        discounts = {
            FactionRank.HATED: 0.0,
            FactionRank.HOSTILE: 0.0,
            FactionRank.UNFRIENDLY: 0.0,
            FactionRank.NEUTRAL: 0.0,
            FactionRank.FRIENDLY: 0.05,
            FactionRank.HONORED: 0.10,
            FactionRank.REVERED: 0.15,
            FactionRank.EXALTED: 0.20,
        }
        return discounts.get(self, 0.0)


# ═══════════════════════════════════════════════════════════════
# КЛАСС ФРАКЦИИ
# ═══════════════════════════════════════════════════════════════

@dataclass
class Faction:
    """
    Фракция
    
    Представляет одну фракцию в мире
    """
    faction_id: str
    name: str
    name_ru: str
    description: str = ""
    description_ru: str = ""
    icon: str = "🏛️"
    color: str = Colors.WHITE
    
    # Отношения
    relations: Dict[str, FactionRelation] = field(default_factory=dict)
    
    # Награды
    rewards: Dict[FactionRank, List[str]] = field(default_factory=dict)
    vendors: List[str] = field(default_factory=list)
    quests: List[str] = field(default_factory=list)
    
    # Свойства
    is_pvp: bool = False
    is_player_faction: bool = False
    parent_faction: Optional[str] = None
    child_factions: List[str] = field(default_factory=list)
    
    def get_relation(self, other_faction_id: str) -> FactionRelation:
        """Получить отношение к другой фракции"""
        return self.relations.get(other_faction_id, FactionRelation.NEUTRAL)
    
    def set_relation(self, other_faction_id: str, relation: FactionRelation):
        """Установить отношение"""
        self.relations[other_faction_id] = relation
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'faction_id': self.faction_id,
            'name': self.name,
            'name_ru': self.name_ru,
            'relations': {k: v.name for k, v in self.relations.items()},
            'is_pvp': self.is_pvp,
            'is_player_faction': self.is_player_faction,
        }


# ═══════════════════════════════════════════════════════════════
# РЕПУТАЦИЯ ИГРОКА
# ═══════════════════════════════════════════════════════════════

@dataclass
class PlayerReputation:
    """
    Репутация игрока
    
    Репутация с конкретной фракцией
    """
    faction_id: str
    reputation: int = 0
    last_change: float = 0.0
    total_earned: int = 0
    total_lost: int = 0
    
    @property
    def rank(self) -> FactionRank:
        """Получить ранг"""
        for rank in FactionRank:
            if rank.min_reputation <= self.reputation < rank.max_reputation:
                return rank
        return FactionRank.NEUTRAL
    
    @property
    def progress_to_next_rank(self) -> float:
        """Прогресс до следующего ранга"""
        current_rank = self.rank
        next_rank_index = list(FactionRank).index(current_rank) + 1
        
        if next_rank_index >= len(FactionRank):
            return 100.0
        
        next_rank = list(FactionRank)[next_rank_index]
        current_min = current_rank.min_reputation
        next_min = next_rank.min_reputation
        
        progress = ((self.reputation - current_min) / (next_min - current_min)) * 100
        return min(100.0, max(0.0, progress))
    
    def add_reputation(self, amount: int):
        """
        Добавить репутацию
        
        Args:
            amount: Количество
        """
        if amount > 0:
            self.reputation += amount
            self.total_earned += amount
        elif amount < 0:
            self.reputation = max(-10000, self.reputation + amount)
            self.total_lost += abs(amount)
        
        self.last_change = time.time()
    
    def get_discount(self) -> float:
        """Получить скидку"""
        return self.rank.discount_percent
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'faction_id': self.faction_id,
            'reputation': self.reputation,
            'last_change': self.last_change,
            'total_earned': self.total_earned,
            'total_lost': self.total_lost,
        }


# ═══════════════════════════════════════════════════════════════
# БАЗА ДАННЫХ ФРАКЦИЙ
# ═══════════════════════════════════════════════════════════════

FACTION_DATABASE = {
    'alliance': {
        'faction_id': 'alliance',
        'name': 'Alliance',
        'name_ru': 'Альянс',
        'description': 'Alliance of human kingdoms',
        'description_ru': 'Альянс человеческих королевств',
        'icon': '🛡️',
        'color': Colors.BLUE,
        'is_pvp': True,
        'is_player_faction': True,
    },
    'horde': {
        'faction_id': 'horde',
        'name': 'Horde',
        'name_ru': 'Орда',
        'description': 'Horde of orcish clans',
        'description_ru': 'Орда орочьих кланов',
        'icon': '⚔️',
        'color': Colors.RED,
        'is_pvp': True,
        'is_player_faction': True,
    },
    'merchants_guild': {
        'faction_id': 'merchants_guild',
        'name': 'Merchants Guild',
        'name_ru': 'Гильдия Торговцев',
        'description': 'Powerful trade organization',
        'description_ru': 'Мощная торговая организация',
        'icon': '💰',
        'color': Colors.GOLD,
        'is_pvp': False,
    },
    'mages_circle': {
        'faction_id': 'mages_circle',
        'name': 'Circle of Mages',
        'name_ru': 'Круг Магов',
        'description': 'Order of powerful mages',
        'description_ru': 'Орден могущественных магов',
        'icon': '🔮',
        'color': Colors.PURPLE,
        'is_pvp': False,
    },
    'thieves_guild': {
        'faction_id': 'thieves_guild',
        'name': 'Thieves Guild',
        'name_ru': 'Гильдия Воров',
        'description': 'Secret organization of thieves',
        'description_ru': 'Тайная организация воров',
        'icon': '🗡️',
        'color': Colors.DIM if hasattr(Colors, 'DIM') else Colors.WHITE,
        'is_pvp': False,
    },
}


# ═══════════════════════════════════════════════════════════════
# МЕНЕДЖЕР ФРАКЦИЙ
# ═══════════════════════════════════════════════════════════════

class FactionManager:
    """
    Менеджер фракций
    
    Управляет фракциями и репутацией
    """
    
    def __init__(self):
        """Инициализация менеджера"""
        self.factions: Dict[str, Faction] = {}
        self.player_reputations: Dict[str, PlayerReputation] = {}
        
        self.logger = GameLogger.get_instance()
        self.randomizer = Randomizer.get_instance()
        
        self._initialize_factions()
        
        self.logger.info("FactionManager инициализирован", "WORLD")
    
    def _initialize_factions(self):
        """Инициализировать фракции"""
        for faction_id, faction_data in FACTION_DATABASE.items():
            faction = Faction(
                faction_id=faction_id,
                name=faction_data.get('name', 'Unknown'),
                name_ru=faction_data.get('name_ru', 'Неизвестно'),
                description=faction_data.get('description', ''),
                description_ru=faction_data.get('description_ru', ''),
                icon=faction_data.get('icon', '🏛️'),
                color=faction_data.get('color', Colors.WHITE),
                is_pvp=faction_data.get('is_pvp', False),
                is_player_faction=faction_data.get('is_player_faction', False),
            )
            
            self.factions[faction_id] = faction
        
        # Установка отношений
        self.factions['alliance'].set_relation('horde', FactionRelation.AT_WAR)
        self.factions['horde'].set_relation('alliance', FactionRelation.AT_WAR)
        
        self.logger.info(f"Инициализировано {len(self.factions)} фракций", "WORLD")
    
    def get_faction(self, faction_id: str) -> Optional[Faction]:
        """Получить фракцию по ID"""
        return self.factions.get(faction_id)
    
    def get_reputation(self, faction_id: str) -> Optional[PlayerReputation]:
        """Получить репутацию с фракцией"""
        if faction_id not in self.player_reputations:
            self.player_reputations[faction_id] = PlayerReputation(faction_id=faction_id)
        
        return self.player_reputations[faction_id]
    
    def add_reputation(self, faction_id: str, amount: int):
        """
        Добавить репутацию
        
        Args:
            faction_id: ID фракции
            amount: Количество
        """
        rep = self.get_reputation(faction_id)
        
        if rep:
            old_rank = rep.rank
            rep.add_reputation(amount)
            new_rank = rep.rank
            
            # Уведомление о повышении ранга
            if new_rank != old_rank:
                self.logger.info(f"Репутация с {faction_id} повышена до {new_rank.name_ru}", "FACTIONS")
    
    def get_discount(self, faction_id: str) -> float:
        """Получить скидку от фракции"""
        rep = self.get_reputation(faction_id)
        
        if rep:
            return rep.get_discount()
        
        return 0.0
    
    def get_total_discount(self) -> float:
        """Получить общую скидку от всех фракций"""
        total_discount = 0.0
        
        for faction_id in self.factions:
            discount = self.get_discount(faction_id)
            total_discount = max(total_discount, discount)
        
        return total_discount
    
    def get_relation_between(self, 
                            faction1_id: str,
                            faction2_id: str) -> FactionRelation:
        """
        Получить отношение между фракциями
        
        Args:
            faction1_id: ID первой фракции
            faction2_id: ID второй фракции
        
        Returns:
            Отношение
        """
        faction1 = self.get_faction(faction1_id)
        
        if faction1:
            return faction1.get_relation(faction2_id)
        
        return FactionRelation.NEUTRAL
    
    def set_relation(self, 
                    faction1_id: str,
                    faction2_id: str,
                    relation: FactionRelation):
        """
        Установить отношение между фракциями
        
        Args:
            faction1_id: ID первой фракции
            faction2_id: ID второй фракции
            relation: Отношение
        """
        faction1 = self.get_faction(faction1_id)
        faction2 = self.get_faction(faction2_id)
        
        if faction1 and faction2:
            faction1.set_relation(faction2_id, relation)
            faction2.set_relation(faction1_id, relation)
            
            self.logger.info(f"Отношения между {faction1_id} и {faction2_id}: {relation.name}", "FACTIONS")
    
    def get_statistics(self) -> Dict:
        """Получить статистику"""
        ranks_count = {}
        
        for rep in self.player_reputations.values():
            rank_name = rep.rank.name
            ranks_count[rank_name] = ranks_count.get(rank_name, 0) + 1
        
        return {
            'total_factions': len(self.factions),
            'tracked_reputations': len(self.player_reputations),
            'ranks': ranks_count,
        }
    
    def print_reputations(self):
        """Вывести репутации"""
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' РЕПУТАЦИИ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        for faction_id, rep in self.player_reputations.items():
            faction = self.get_faction(faction_id)
            
            if faction:
                rank_color = rep.rank.color
                print(f"  {faction.icon} {faction.name_ru}")
                print(f"     Репутация: {rep.reputation:,}")
                print(f"     Ранг: {rank_color}{rep.rank.name_ru}{Colors.RESET}")
                print(f"     Прогресс: {rep.progress_to_next_rank:.1f}%")
                print(f"     Скидка: {rep.get_discount()*100:.0f}%")
                print()
        
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'factions': {fid: f.to_dict() for fid, f in self.factions.items()},
            'player_reputations': {fid: r.to_dict() for fid, r in self.player_reputations.items()},
        }
    
    def from_dict(self, data: Dict):
        """Десериализовать"""
        for faction_id, faction_data in data.get('factions', {}).items():
            if faction_id in self.factions:
                faction = self.factions[faction_id]
                for other_id, relation_name in faction_data.get('relations', {}).items():
                    faction.set_relation(other_id, FactionRelation[relation_name])
        
        for faction_id, rep_data in data.get('player_reputations', {}).items():
            if faction_id in self.factions:
                rep = PlayerReputation(
                    faction_id=faction_id,
                    reputation=rep_data.get('reputation', 0),
                    last_change=rep_data.get('last_change', 0.0),
                    total_earned=rep_data.get('total_earned', 0),
                    total_lost=rep_data.get('total_lost', 0),
                )
                self.player_reputations[faction_id] = rep


# ═══════════════════════════════════════════════════════════════
# ТЕСТИРОВАНИЕ
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    from ui.colors import Colors, bold, colorize
    
    print("\n" + "=" * 70)
    print(bold(colorize("🏛️ FACTION SYSTEM TEST", Colors.CYAN)))
    print("=" * 70 + "\n")
    
    # Менеджер фракций
    faction_manager = FactionManager()
    
    print(f"{Colors.GREEN}✓ FactionManager создан{Colors.RESET}")
    print(f"  Фракций: {len(faction_manager.factions)}\n")
    
    # Добавление репутации
    print(f"{Colors.YELLOW}Изменение репутации:{Colors.RESET}\n")
    
    faction_manager.add_reputation('alliance', 5000)
    faction_manager.add_reputation('merchants_guild', 10000)
    faction_manager.add_reputation('mages_circle', 25000)
    
    # Вывод репутаций
    print(f"{Colors.YELLOW}Репутации:{Colors.RESET}")
    faction_manager.print_reputations()
    
    # Отношения
    print(f"{Colors.YELLOW}Отношения:{Colors.RESET}\n")
    
    relation = faction_manager.get_relation_between('alliance', 'horde')
    print(f"  Альянс ↔ Орда: {relation.color}{relation.name_ru}{Colors.RESET}")
    
    # Скидки
    print(f"\n{Colors.YELLOW}Скидки:{Colors.RESET}")
    print(f"  Общая скидка: {faction_manager.get_total_discount()*100:.0f}%")
    
    # Статистика
    print(f"\n{Colors.YELLOW}Статистика:{Colors.RESET}")
    stats = faction_manager.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print(f"\n{Colors.GREEN}✓ FACTIONS TEST COMPLETE!{Colors.RESET}\n")