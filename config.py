# config.py
"""
Конфигурация игры Battle Heroes: Legends Arena

Этот файл содержит все настройки, константы и баланс игры.
Централизованное управление параметрами для легкой настройки.

Использование:
    from config import CONFIG, COMBAT_CONFIG, ECONOMY_CONFIG
"""

import os
from typing import Dict, Any, List
from datetime import datetime

# ═══════════════════════════════════════════════════════════════
# ВЕРСИЯ ИГРЫ
# ═══════════════════════════════════════════════════════════════

VERSION = "1.0.0"
VERSION_NAME = "Alpha Release"
BUILD_DATE = datetime.now().strftime("%Y-%m-%d")
AUTHOR = "Battle Heroes Team"
GAME_TITLE = "Battle Heroes: Legends Arena"

# ═══════════════════════════════════════════════════════════════
# ПУТИ И ДИРЕКТОРИИ
# ═══════════════════════════════════════════════════════════════

# Базовая директория проекта
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Директории для данных
DIRS = {
    'saves': os.path.join(BASE_DIR, 'saves'),
    'logs': os.path.join(BASE_DIR, 'logs'),
    'assets': os.path.join(BASE_DIR, 'assets'),
    'data': os.path.join(BASE_DIR, 'data'),
}

# Файлы
FILES = {
    'settings': os.path.join(DIRS['data'], 'settings.json'),
    'database': os.path.join(DIRS['data'], 'database.json'),
    'log': os.path.join(DIRS['logs'], f'game_{datetime.now().strftime("%Y%m%d")}.log'),
}

# ═══════════════════════════════════════════════════════════════
# ОСНОВНЫЕ НАСТРОЙКИ ИГРЫ
# ═══════════════════════════════════════════════════════════════

GAME_CONFIG = {
    # Отображение
    'title': GAME_TITLE,
    'version': VERSION,
    'language': 'ru',
    'encoding': 'utf-8',
    
    # Терминал
    'terminal_width': 80,
    'terminal_height': 24,
    'min_width': 60,
    'min_height': 20,
    
    # Производительность
    'fps_limit': 60,
    'update_interval': 0.016,  # ~60 FPS
    'animation_speed': 1.0,
    'auto_save_interval': 300,  # секунд (5 минут)
    
    # Звук (ASCII эмуляция)
    'sound_enabled': False,
    'music_enabled': False,
    'volume': 0.7,
}

# ═══════════════════════════════════════════════════════════════
# НАСТРОЙКИ БОЕВОЙ СИСТЕМЫ
# ═══════════════════════════════════════════════════════════════

COMBAT_CONFIG = {
    # Базовые параметры
    'base_attack': 20,
    'base_defense': 10,
    'base_hp': 100,
    'base_mana': 50,
    'base_speed': 10,
    'base_crit_chance': 0.05,  # 5%
    'base_crit_damage': 2.0,   # 200%
    'base_dodge_chance': 0.05, # 5%
    'base_block_chance': 0.10, # 10%
    'base_block_reduction': 0.50, # 50% урона блокируется
    
    # Множители урона по типам
    'damage_multipliers': {
        'physical': {
            'physical': 1.0,
            'magic': 1.0,
            'light': 1.0,
            'dark': 1.0,
        },
        'magic': {
            'physical': 1.0,
            'magic': 1.0,
            'light': 1.2,
            'dark': 0.8,
        },
        'light': {
            'physical': 1.0,
            'magic': 1.0,
            'light': 0.5,
            'dark': 2.0,
        },
        'dark': {
            'physical': 1.0,
            'magic': 1.0,
            'light': 2.0,
            'dark': 0.5,
        },
    },
    
    # Формулы расчета
    'formulas': {
        'damage': '(attack * skill_power) - (defense * 0.5)',
        'magic_damage': '(magic_power * spell_power) - (magic_resist * 0.3)',
        'heal': '(heal_power * target.max_hp * 0.1) + heal_bonus',
        'crit_chance': 'base_crit + (luck * 0.001)',
        'dodge_chance': 'base_dodge + (agility * 0.002)',
        'block_chance': 'base_block + (strength * 0.001)',
    },
    
    # Статус-эффекты
    'status_effects': {
        'burn': {'damage_percent': 0.05, 'duration': 3},
        'poison': {'damage_percent': 0.08, 'duration': 4},
        'freeze': {'stun_duration': 1, 'damage_reduction': 0.5},
        'stun': {'stun_duration': 1},
        'bleed': {'damage_percent': 0.06, 'duration': 3},
        'buff_attack': {'attack_bonus': 0.20, 'duration': 3},
        'buff_defense': {'defense_bonus': 0.30, 'duration': 3},
        'buff_speed': {'speed_bonus': 0.25, 'duration': 3},
    },
    
    # Боевые режимы
    'battle_modes': {
        'normal': {'xp_multiplier': 1.0, 'gold_multiplier': 1.0},
        'hard': {'xp_multiplier': 1.5, 'gold_multiplier': 1.3, 'enemy_buff': 1.2},
        'expert': {'xp_multiplier': 2.0, 'gold_multiplier': 1.5, 'enemy_buff': 1.5},
        'legend': {'xp_multiplier': 3.0, 'gold_multiplier': 2.0, 'enemy_buff': 2.0},
    },
    
    # Инициатива и ходы
    'turn_system': {
        'base_initiative': 10,
        'speed_factor': 0.5,
        'action_points_max': 3,
        'action_point_cost': {
            'attack': 2,
            'defend': 1,
            'skill': 2,
            'item': 1,
            'move': 1,
            'ultimate': 3,
        },
    },
}

# ═══════════════════════════════════════════════════════════════
# НАСТРОЙКИ ПЕРСОНАЖЕЙ
# ═══════════════════════════════════════════════════════════════

CHARACTER_CONFIG = {
    # Классы героев
    'hero_classes': {
        'warrior': {
            'name': 'Воин',
            'icon': '⚔️',
            'color': 'YELLOW',
            'base_stats': {
                'hp': 120,
                'mana': 40,
                'attack': 25,
                'defense': 15,
                'magic': 5,
                'speed': 8,
            },
            'stat_growth': {
                'hp': 15,
                'mana': 5,
                'attack': 3,
                'defense': 2,
                'magic': 1,
                'speed': 1,
            },
            'xp_multiplier': 1.5,  # Получает больше опыта
        },
        'mage': {
            'name': 'Маг',
            'icon': '🔮',
            'color': 'PURPLE',
            'base_stats': {
                'hp': 80,
                'mana': 120,
                'attack': 10,
                'defense': 8,
                'magic': 30,
                'speed': 10,
            },
            'stat_growth': {
                'hp': 8,
                'mana': 15,
                'attack': 1,
                'defense': 1,
                'magic': 4,
                'speed': 1,
            },
            'xp_multiplier': 1.0,
        },
        'archer': {
            'name': 'Лучник',
            'icon': '🏹',
            'color': 'GREEN',
            'base_stats': {
                'hp': 90,
                'mana': 60,
                'attack': 22,
                'defense': 10,
                'magic': 8,
                'speed': 15,
            },
            'stat_growth': {
                'hp': 10,
                'mana': 8,
                'attack': 3,
                'defense': 1,
                'magic': 1,
                'speed': 2,
            },
            'xp_multiplier': 1.2,
        },
        'paladin': {
            'name': 'Паладин',
            'icon': '✝️',
            'color': 'GOLD',
            'base_stats': {
                'hp': 130,
                'mana': 80,
                'attack': 18,
                'defense': 18,
                'magic': 15,
                'speed': 7,
            },
            'stat_growth': {
                'hp': 12,
                'mana': 10,
                'attack': 2,
                'defense': 2,
                'magic': 2,
                'speed': 1,
            },
            'xp_multiplier': 1.3,
        },
        'necromancer': {
            'name': 'Некромант',
            'icon': '💀',
            'color': 'MAGENTA',
            'base_stats': {
                'hp': 85,
                'mana': 110,
                'attack': 12,
                'defense': 9,
                'magic': 28,
                'speed': 9,
            },
            'stat_growth': {
                'hp': 9,
                'mana': 14,
                'attack': 1,
                'defense': 1,
                'magic': 4,
                'speed': 1,
            },
            'xp_multiplier': 1.1,
        },
        'druid': {
            'name': 'Друид',
            'icon': '🌿',
            'color': 'LIME',
            'base_stats': {
                'hp': 100,
                'mana': 90,
                'attack': 15,
                'defense': 12,
                'magic': 20,
                'speed': 11,
            },
            'stat_growth': {
                'hp': 11,
                'mana': 12,
                'attack': 2,
                'defense': 1,
                'magic': 3,
                'speed': 1,
            },
            'xp_multiplier': 1.15,
        },
        'assassin': {
            'name': 'Ассасин',
            'icon': '🗡️',
            'color': 'SILVER',
            'base_stats': {
                'hp': 85,
                'mana': 50,
                'attack': 28,
                'defense': 9,
                'magic': 6,
                'speed': 20,
            },
            'stat_growth': {
                'hp': 9,
                'mana': 6,
                'attack': 4,
                'defense': 1,
                'magic': 1,
                'speed': 3,
            },
            'xp_multiplier': 1.25,
        },
        'bard': {
            'name': 'Бард',
            'icon': '🎵',
            'color': 'PINK',
            'base_stats': {
                'hp': 90,
                'mana': 100,
                'attack': 14,
                'defense': 10,
                'magic': 18,
                'speed': 12,
            },
            'stat_growth': {
                'hp': 10,
                'mana': 12,
                'attack': 1,
                'defense': 1,
                'magic': 2,
                'speed': 2,
            },
            'xp_multiplier': 1.1,
        },
    },
    
    # Типы солдат
    'soldier_types': {
        'infantry': {
            'name': 'Пехотинец',
            'icon': '🛡️',
            'base_stats': {
                'hp': 100,
                'attack': 15,
                'defense': 18,
                'speed': 8,
            },
            'role': 'tank',
            'counters': ['cavalry'],
            'weak_against': ['archer'],
        },
        'archer': {
            'name': 'Стрелок',
            'icon': '🏹',
            'base_stats': {
                'hp': 70,
                'attack': 22,
                'defense': 8,
                'speed': 12,
            },
            'role': 'ranged',
            'counters': ['infantry'],
            'weak_against': ['cavalry'],
        },
        'cavalry': {
            'name': 'Кавалерист',
            'icon': '🐴',
            'base_stats': {
                'hp': 110,
                'attack': 20,
                'defense': 12,
                'speed': 15,
            },
            'role': 'charger',
            'counters': ['archer'],
            'weak_against': ['infantry'],
        },
        'mage': {
            'name': 'Боевой Маг',
            'icon': '🔮',
            'base_stats': {
                'hp': 60,
                'attack': 8,
                'defense': 6,
                'magic': 25,
                'speed': 10,
            },
            'role': 'magic',
            'counters': [],
            'weak_against': ['assassin'],
        },
        'healer': {
            'name': 'Целитель',
            'icon': '⚕️',
            'base_stats': {
                'hp': 75,
                'attack': 5,
                'defense': 10,
                'magic': 20,
                'speed': 9,
            },
            'role': 'support',
            'counters': [],
            'weak_against': ['all'],
        },
    },
    
    # Максимальные уровни
    'max_levels': {
        'hero': 100,
        'soldier': 50,
        'enemy': 100,
        'boss': 150,
    },
}

# ═══════════════════════════════════════════════════════════════
# НАСТРОЙКИ ПРОГРЕССИИ
# ═══════════════════════════════════════════════════════════════

PROGRESSION_CONFIG = {
    # Опыт и уровни
    'leveling': {
        'base_xp': 100,
        'xp_curve': 1.5,  # Экспоненциальный рост
        'max_level': 100,
        'xp_per_level': {
            '1-10': 100,
            '11-20': 200,
            '21-30': 350,
            '31-40': 550,
            '41-50': 800,
            '51-60': 1100,
            '61-70': 1500,
            '71-80': 2000,
            '81-90': 2700,
            '91-100': 3500,
        },
    },
    
    # Очки характеристик
    'stat_points': {
        'per_level': 3,
        'max_per_stat': 50,
        'reset_cost': 1000,  # Золото для сброса
    },
    
    # Навыки
    'skills': {
        'max_skills': 8,
        'skill_points_per_level': 1,
        'max_skill_level': 10,
        'skill_cost_base': 1,
        'skill_cost_increase': 1,
    },
    
    # Достижения
    'achievements': {
        'total_slots': 100,
        'reward_xp': 500,
        'reward_gold': 1000,
        'reward_items': True,
    },
}

# ═══════════════════════════════════════════════════════════════
# ЭКОНОМИКА И РЕСУРСЫ
# ═══════════════════════════════════════════════════════════════

ECONOMY_CONFIG = {
    # Стартовые ресурсы
    'starting_resources': {
        'gold': 500,
        'gems': 50,
        'food': 100,
        'wood': 50,
        'stone': 50,
        'iron': 30,
        'crystals': 10,
    },
    
    # Цены
    'prices': {
        'heal_potion_small': 25,
        'heal_potion_medium': 50,
        'heal_potion_large': 100,
        'mana_potion_small': 20,
        'mana_potion_medium': 40,
        'mana_potion_large': 80,
        'revive_scroll': 500,
        'teleport_scroll': 200,
        
        'weapon_common': 100,
        'weapon_uncommon': 250,
        'weapon_rare': 500,
        'weapon_epic': 1000,
        'weapon_legendary': 2500,
        
        'armor_common': 80,
        'armor_uncommon': 200,
        'armor_rare': 400,
        'armor_epic': 800,
        'armor_legendary': 2000,
        
        'gear_upgrade': 150,
        'gem_socket': 300,
        'enchantment': 250,
    },
    
    # Доход
    'income': {
        'battle_victory_base': 100,
        'battle_victory_per_level': 10,
        'quest_reward_base': 200,
        'quest_reward_per_difficulty': 100,
        'daily_bonus': 500,
        'tax_rate': 0.10,  # 10% налог
    },
    
    # Торговля
    'trade': {
        'buy_multiplier': 1.0,
        'sell_multiplier': 0.6,  # Продажа за 60% цены
        'price_fluctuation': 0.20,  # ±20% колебание цен
        'restock_time': 86400,  # 24 часа в секундах
    },
    
    # Содержание армии
    'upkeep': {
        'soldier_per_day': 5,
        'hero_per_day': 20,
        'food_per_soldier': 1,
        'food_per_hero': 5,
    },
}

# ═══════════════════════════════════════════════════════════════
# ПРЕДМЕТЫ И ЭКИПИРОВКА
# ═══════════════════════════════════════════════════════════════

ITEMS_CONFIG = {
    # Редкость предметов
    'rarity': {
        'common': {
            'name': 'Обычный',
            'color': 'SILVER',
            'icon': '⚪',
            'stat_multiplier': 1.0,
            'drop_rate': 0.50,
        },
        'uncommon': {
            'name': 'Необычный',
            'color': 'GREEN',
            'icon': '🟢',
            'stat_multiplier': 1.3,
            'drop_rate': 0.30,
        },
        'rare': {
            'name': 'Редкий',
            'color': 'BLUE',
            'icon': '🔵',
            'stat_multiplier': 1.6,
            'drop_rate': 0.15,
        },
        'epic': {
            'name': 'Эпический',
            'color': 'PURPLE',
            'icon': '🟣',
            'stat_multiplier': 2.0,
            'drop_rate': 0.04,
        },
        'legendary': {
            'name': 'Легендарный',
            'color': 'ORANGE',
            'icon': '🟠',
            'stat_multiplier': 2.5,
            'drop_rate': 0.009,
        },
        'artifact': {
            'name': 'Артефакт',
            'color': 'RED',
            'icon': '🔴',
            'stat_multiplier': 3.0,
            'drop_rate': 0.001,
        },
    },
    
    # Типы предметов
    'item_types': {
        'weapon': ['sword', 'axe', 'spear', 'dagger', 'bow', 'staff', 'wand'],
        'armor': ['helmet', 'chest', 'legs', 'boots', 'gloves', 'shield'],
        'accessory': ['ring', 'amulet', 'belt', 'cloak'],
        'consumable': ['potion', 'scroll', 'food', 'bomb'],
        'material': ['ore', 'wood', 'cloth', 'gem'],
        'quest': ['key', 'letter', 'token'],
    },
    
    # Инвентарь
    'inventory': {
        'base_slots': 20,
        'max_slots': 100,
        'slot_upgrade_cost': 100,
        'stack_size': {
            'consumable': 99,
            'material': 999,
            'equipment': 1,
            'quest': 1,
        },
    },
    
    # Крафт
    'crafting': {
        'success_rate_base': 0.80,
        'crit_success_rate': 0.10,
        'fail_rate': 0.10,
        'material_return_on_fail': 0.50,
    },
}

# ═══════════════════════════════════════════════════════════════
# МИР И ЛОКАЦИИ
# ═══════════════════════════════════════════════════════════════

WORLD_CONFIG = {
    # Карта
    'map': {
        'starting_zone': 'newbie_village',
        'max_zones': 50,
        'zone_size': 'medium',
        'travel_time_base': 5,  # секунд
    },
    
    # Локации
    'locations': {
        'city': {'safety': 1.0, 'services': ['shop', 'inn', 'bank', 'guild']},
        'village': {'safety': 0.9, 'services': ['shop', 'inn']},
        'forest': {'safety': 0.6, 'services': []},
        'dungeon': {'safety': 0.3, 'services': []},
        'wilderness': {'safety': 0.5, 'services': []},
        'arena': {'safety': 1.0, 'services': ['battle']},
    },
    
    # Погода
    'weather': {
        'clear': {'visibility': 1.0, 'effect': 'none'},
        'rain': {'visibility': 0.8, 'effect': 'water_magic_bonus'},
        'snow': {'visibility': 0.7, 'effect': 'speed_penalty'},
        'fog': {'visibility': 0.5, 'effect': 'accuracy_penalty'},
        'storm': {'visibility': 0.3, 'effect': 'lightning_damage'},
    },
    
    # Время
    'time': {
        'day_length': 600,  # секунд (10 минут)
        'night_length': 300,  # секунд (5 минут)
        'day_effect': 'visibility_bonus',
        'night_effect': 'stealth_bonus',
    },
}

# ═══════════════════════════════════════════════════════════════
# ИИ И ВРАГИ
# ═══════════════════════════════════════════════════════════════

ENEMY_CONFIG = {
    # Типы врагов
    'enemy_types': {
        'goblin': {'difficulty': 1, 'group_size': [3, 8]},
        'orc': {'difficulty': 2, 'group_size': [2, 5]},
        'skeleton': {'difficulty': 1, 'group_size': [4, 10]},
        'zombie': {'difficulty': 1, 'group_size': [3, 7]},
        'bandit': {'difficulty': 2, 'group_size': [2, 6]},
        'wolf': {'difficulty': 1, 'group_size': [2, 5]},
        'dragon': {'difficulty': 5, 'group_size': [1, 1]},
        'demon': {'difficulty': 4, 'group_size': [1, 3]},
    },
    
    # Скейлинг врагов
    'scaling': {
        'stat_per_player_level': 0.8,
        'min_level_difference': -5,
        'max_level_difference': 10,
        'elite_chance': 0.10,
        'boss_chance': 0.02,
    },
    
    # Поведение ИИ
    'ai_behavior': {
        'aggressive': 0.40,
        'defensive': 0.30,
        'balanced': 0.30,
        'flee_threshold': 0.20,  # 20% HP
        'focus_low_hp': True,
        'use_abilities': True,
    },
}

# ═══════════════════════════════════════════════════════════════
# UI И ОТОБРАЖЕНИЕ
# ═══════════════════════════════════════════════════════════════

UI_CONFIG = {
    # Анимации
    'animations': {
        'enabled': True,
        'speed': 1.0,
        'typewriter_delay': 0.03,
        'fade_duration': 0.5,
        'transition_duration': 0.3,
    },
    
    # Цвета
    'colors': {
        'primary': 'CYAN',
        'secondary': 'GOLD',
        'success': 'GREEN',
        'warning': 'YELLOW',
        'error': 'RED',
        'info': 'WHITE',
    },
    
    # Шрифты (ASCII стили)
    'fonts': {
        'title': 'bold',
        'heading': 'bold_underline',
        'body': 'normal',
        'emphasis': 'bold',
        'disabled': 'dim',
    },
    
    # Размеры
    'sizes': {
        'box_width': 60,
        'box_height': 20,
        'progress_bar_length': 30,
        'log_history': 100,
    },
}

# ═══════════════════════════════════════════════════════════════
# СОХРАНЕНИЯ И ЗАГРУЗКА
# ═══════════════════════════════════════════════════════════════

SAVE_CONFIG = {
    'format': 'json',
    'compression': False,
    'encryption': False,
    'auto_save': True,
    'auto_save_interval': 300,  # секунд
    'max_save_slots': 10,
    'backup_copies': 3,
    'save_on_exit': True,
    'save_on_level_up': True,
    'save_on_boss_defeat': True,
}

# ═══════════════════════════════════════════════════════════════
# ОТЛАДКА И РАЗРАБОТКА
# ═══════════════════════════════════════════════════════════════

DEBUG_CONFIG = {
    'enabled': False,
    'god_mode': False,
    'infinite_resources': False,
    'instant_level_up': False,
    'no_enemy_damage': False,
    'always_crit': False,
    'reveal_map': False,
    'log_level': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    'profiling': False,
    'test_mode': False,
}

# ═══════════════════════════════════════════════════════════════
# ОБЪЕДИНЕННЫЙ КОНФИГ
# ═══════════════════════════════════════════════════════════════

CONFIG = {
    'version': VERSION,
    'game': GAME_CONFIG,
    'combat': COMBAT_CONFIG,
    'character': CHARACTER_CONFIG,
    'progression': PROGRESSION_CONFIG,
    'economy': ECONOMY_CONFIG,
    'items': ITEMS_CONFIG,
    'world': WORLD_CONFIG,
    'enemy': ENEMY_CONFIG,
    'ui': UI_CONFIG,
    'save': SAVE_CONFIG,
    'debug': DEBUG_CONFIG,
    'dirs': DIRS,
    'files': FILES,
    'GAME_TITLE': 'Battle Heroes: Legends Arena',
    'GAME_VERSION': '1.0.0',
    'MAX_LEVEL': 100,
    'MAX_INVENTORY_SLOTS': 40,
    'AUTO_SAVE': True,
    'AUTO_SAVE_INTERVAL': 300,
    'DEBUG_MODE': False,
}

# ═══════════════════════════════════════════════════════════════
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ═══════════════════════════════════════════════════════════════

def get_config(key: str, default: Any = None) -> Any:

    """
    Получить значение из конфига по ключу
    
    Args:
        key: Ключ в формате 'section.subsection.key'
        default: Значение по умолчанию
    
    Returns:
        Значение конфигурации
    """
    keys = key.split('.')
    value = CONFIG
    
    for k in keys:
        if isinstance(value, dict) and k in value:
            value = value[k]
        else:
            return default
    
    return value


def set_config(key: str, value: Any) -> bool:
    """
    Установить значение в конфиге
    
    Args:
        key: Ключ в формате 'section.subsection.key'
        value: Новое значение
    
    Returns:
        True если успешно, False если ключ не найден
    """
    keys = key.split('.')
    config = CONFIG
    
    for k in keys[:-1]:
        if k in config:
            config = config[k]
        else:
            return False
    
    if keys[-1] in config:
        config[keys[-1]] = value
        return True
    return False


def print_config_summary():
    """Вывести краткую сводку конфигурации"""
    # Импортируем здесь, чтобы избежать циклических импортов
    try:
        from ui.colors import Colors, bold, colorize
    except ImportError:
        # Если ui.colors еще нет, используем простой вывод
        print("\n" + "=" * 60)
        print(" КОНФИГУРАЦИЯ ИГРЫ ".center(60))
        print("=" * 60 + "\n")
        
        print(f"  Название: {GAME_TITLE}")
        print(f"  Версия: {VERSION} ({VERSION_NAME})")
        print(f"  Дата сборки: {BUILD_DATE}")
        print(f"  Автор: {AUTHOR}\n")
        
        print(f"  ✓ Конфигурация загружена успешно")
        print(f"  ✓ Все модули готовы к работе\n")
        
        print(f"  Разделы конфигурации:")
        sections = [
            'game', 'combat', 'character', 'progression',
            'economy', 'items', 'world', 'enemy', 'ui', 'save', 'debug'
        ]
        for section in sections:
            print(f"    • {section}")
        
        print(f"\n" + "=" * 60 + "\n")
        return
    
    # Если импорт успешен, используем цвета
    print(f"\n{Colors.CYAN}{'═' * 60}{Colors.RESET}")
    print(f"{Colors.CYAN}{Colors.BOLD}{' КОНФИГУРАЦИЯ ИГРЫ '.center(60)}{Colors.RESET}")
    print(f"{Colors.CYAN}{'═' * 60}{Colors.RESET}\n")
    
    print(f"  {Colors.GOLD}Название:{Colors.RESET} {GAME_TITLE}")
    print(f"  {Colors.GOLD}Версия:{Colors.RESET} {VERSION} ({VERSION_NAME})")
    print(f"  {Colors.GOLD}Дата сборки:{Colors.RESET} {BUILD_DATE}")
    print(f"  {Colors.GOLD}Автор:{Colors.RESET} {AUTHOR}\n")
    
    print(f"  {Colors.GREEN}✓{Colors.RESET} Конфигурация загружена успешно")
    print(f"  {Colors.GREEN}✓{Colors.RESET} Все модули готовы к работе\n")
    
    print(f"  {Colors.YELLOW}Разделы конфигурации:{Colors.RESET}")
    sections = [
        'game', 'combat', 'character', 'progression',
        'economy', 'items', 'world', 'enemy', 'ui', 'save', 'debug'
    ]
    for section in sections:
        print(f"    • {section}")
    
    print(f"\n{Colors.CYAN}{'═' * 60}{Colors.RESET}\n")


# ═══════════════════════════════════════════════════════════════
# ТЕСТИРОВАНИЕ КОНФИГА
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print_config_summary()
    
    # Тест получения значений
    try:
        from ui.colors import Colors, bold, colorize
        print(f"\n{bold(colorize('Тест получения значений:', Colors.CYAN))}\n")
        
        test_keys = [
            'game.title',
            'combat.base_attack',
            'character.hero_classes.warrior.name',
            'economy.starting_resources.gold',
            'progression.leveling.base_xp',
        ]
        
        for key in test_keys:
            value = get_config(key)
            print(f"  {key:<40} = {value}")
        
        print()
    except ImportError:
        print("\nТест получения значений:\n")
        test_keys = [
            'game.title',
            'combat.base_attack',
            'character.hero_classes.warrior.name',
            'economy.starting_resources.gold',
        ]
        
        for key in test_keys:
            value = get_config(key)
            print(f"  {key:<40} = {value}")
        
        print()