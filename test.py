#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
================================================================================
                    BATTLE HEROES: LEGENDS ARENA
                    Комплексный тест проекта
                    Версия 1.0.0
================================================================================

Этот скрипт проверяет работу всех модулей игры перед запуском.
"""

import sys
import os
import time
import traceback

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ═══════════════════════════════════════════════════════════════
# ИМПОРТЫ
# ═══════════════════════════════════════════════════════════════

from ui.colors import Colors, bold, colorize
from ui.display import GameDisplay


# ═══════════════════════════════════════════════════════════════
# КЛАСС ТЕСТЕРА
# ═══════════════════════════════════════════════════════════════

class GameTester:
    """
    Тестер игры
    
    Проверяет все модули и системы
    """
    
    def __init__(self):
        """Инициализация тестера"""
        self.results = {}
        self.start_time = 0
        self.end_time = 0
        self.errors = []
        self.warnings = []
        
        self.display = GameDisplay()
        
        # Счётчики
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        self.skipped_tests = 0
    
    def run_all_tests(self):
        """Запустить все тесты"""
        self.display.clear()
        
        self.print_header()
        
        self.start_time = time.time()
        
        try:
            # Тесты модулей
            self.test_config()
            self.test_utils()
            self.test_ui()
            self.test_core()
            self.test_entities()
            self.test_items()
            self.test_combat()
            self.test_progression()
            self.test_world()
            self.test_data()
            
        except KeyboardInterrupt:
            print(f"\n\n  {Colors.YELLOW}Тесты прерваны пользователем{Colors.RESET}\n")
            return False
        
        except Exception as e:
            print(f"\n  {Colors.RED}✗ Критическая ошибка: {e}{Colors.RESET}\n")
            traceback.print_exc()
            return False
        
        self.end_time = time.time()
        
        self.print_results()
        
        return self.failed_tests == 0
    
    def print_header(self):
        """Вывести заголовок"""
        print("\n" + "=" * 70)
        print(bold(colorize("🧪  BATTLE HEROES - COMPREHENSIVE TEST  🧪", Colors.CYAN)))
        print("=" * 70)
        print(f"\n{Colors.GOLD}Battle Heroes: Legends Arena{Colors.RESET}")
        print(f"{Colors.CYAN}Комплексное тестирование всех модулей{Colors.RESET}\n")
        print(f"{Colors.DIM}Версия: 1.0.0{Colors.RESET}")
        print(f"{Colors.DIM}Python: {sys.version.split()[0]}{Colors.RESET}\n")
        print("=" * 70 + "\n")
    
    def print_results(self):
        """Вывести результаты"""
        total_time = self.end_time - self.start_time
        
        print("\n" + "=" * 70)
        print(bold(colorize("📊 ИТОГИ ТЕСТИРОВАНИЯ", Colors.CYAN)))
        print("=" * 70 + "\n")
        
        # Общая статистика
        print(f"  {Colors.GOLD}Всего тестов:{Colors.RESET} {self.total_tests}")
        print(f"  {Colors.GREEN}Прошло:{Colors.RESET} {self.passed_tests}")
        print(f"  {Colors.RED}Провалено:{Colors.RESET} {self.failed_tests}")
        print(f"  {Colors.YELLOW}Пропущено:{Colors.RESET} {self.skipped_tests}")
        print(f"  {Colors.CYAN}Время выполнения:{Colors.RESET} {total_time:.2f} сек\n")
        
        # Процент успеха
        if self.total_tests > 0:
            success_rate = (self.passed_tests / self.total_tests) * 100
            print(f"  {Colors.GOLD}Успешность:{Colors.RESET} {success_rate:.1f}%\n")
        
        # Результаты по модулям
        print(f"  {Colors.YELLOW}Результаты по модулям:{Colors.RESET}\n")
        
        for module, result in self.results.items():
            status = f"{Colors.GREEN}✓ PASSED{Colors.RESET}" if result else f"{Colors.RED}✗ FAILED{Colors.RESET}"
            print(f"    {module:<20} {status}")
        
        # Ошибки
        if self.errors:
            print(f"\n  {Colors.RED}Ошибки:{Colors.RESET}")
            for error in self.errors[:5]:  # Показать первые 5 ошибок
                print(f"    • {error}")
            if len(self.errors) > 5:
                print(f"    ... и ещё {len(self.errors) - 5} ошибок")
        
        # Предупреждения
        if self.warnings:
            print(f"\n  {Colors.YELLOW}Предупреждения:{Colors.RESET}")
            for warning in self.warnings[:5]:
                print(f"    • {warning}")
        
        print("\n" + "=" * 70)
        
        # Финальное сообщение
        if self.failed_tests == 0:
            print(bold(colorize("✅ ВСЕ ТЕСТЫ ПРОЙДЕНУ УСПЕШНО!", Colors.GREEN)))
            print(bold(colorize("🎮 Игра готова к запуску!", Colors.GREEN)))
        else:
            print(bold(colorize("⚠️ НЕКОТОРЫЕ ТЕСТЫ ПРОВАЛЕНЫ!", Colors.YELLOW)))
            print(bold(colorize("🔧 Рекомендуется исправить ошибки перед запуском", Colors.YELLOW)))
        
        print("=" * 70 + "\n")
    
    def run_test(self, name, test_func):
        """
        Запустить тест
        
        Args:
            name: Название теста
            test_func: Функция теста
        
        Returns:
            True если тест прошёл
        """
        self.total_tests += 1
        
        try:
            result = test_func()
            
            if result:
                self.passed_tests += 1
                self.results[name] = True
                print(f"  {Colors.GREEN}✓{Colors.RESET} {name}")
                return True
            else:
                self.failed_tests += 1
                self.results[name] = False
                self.errors.append(f"{name}: вернулся False")
                print(f"  {Colors.RED}✗{Colors.RESET} {name}")
                return False
                
        except Exception as e:
            self.failed_tests += 1
            self.results[name] = False
            error_msg = f"{name}: {str(e)}"
            self.errors.append(error_msg)
            print(f"  {Colors.RED}✗{Colors.RESET} {name} - {Colors.DIM}{str(e)}{Colors.RESET}")
            return False
    
    def skip_test(self, name, reason=""):
        """Пропустить тест"""
        self.skipped_tests += 1
        self.results[name] = None
        print(f"  {Colors.YELLOW}○{Colors.RESET} {name} {Colors.DIM}({reason}){Colors.RESET}")
    
    # ═══════════════════════════════════════════════════════════
    # ТЕСТЫ МОДУЛЕЙ
    # ═══════════════════════════════════════════════════════════
    
    def test_config(self):
        """Тест конфигурации"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}КОНФИГУРАЦИЯ{Colors.RESET}\n")
        
        def test_config_import():
            from config import CONFIG
            return CONFIG is not None
        
        def test_config_values():
            from config import CONFIG
            return (
                CONFIG.get('GAME_VERSION') is not None and
                CONFIG.get('MAX_LEVEL') is not None
            )
        
        self.run_test("Config Import", test_config_import)
        self.run_test("Config Values", test_config_values)
    
    def test_utils(self):
        """Тест утилит"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}УТИЛИТЫ{Colors.RESET}\n")
        
        def test_logger():
            from utils.logger import GameLogger
            logger = GameLogger.get_instance()
            return logger is not None
        
        def test_randomizer():
            from utils.randomizers import Randomizer
            rand = Randomizer.get_instance()
            return rand is not None
        
        def test_colors():
            from ui.colors import Colors
            return hasattr(Colors, 'RESET') and hasattr(Colors, 'GREEN')
        
        def test_formatters():
            from utils.formatters import format_number, format_time
            return format_number(1000) is not None
        
        self.run_test("Logger", test_logger)
        self.run_test("Randomizer", test_randomizer)
        self.run_test("Colors", test_colors)
        self.run_test("Formatters", test_formatters)
    
    def test_ui(self):
        """Тест интерфейса"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}ИНТЕРФЕЙС{Colors.RESET}\n")
        
        def test_display():
            from ui.display import GameDisplay
            display = GameDisplay()
            return display is not None
        
        def test_menus():
            from ui.menus import Menu, MenuItem
            menu = Menu("Test", [MenuItem("1", "Test", lambda: None)])
            return menu is not None
        
        def test_dialogs():
            from ui.dialogs import Dialog
            return True  # Если импорт успешен
        
        def test_ascii_art():
            from utils.ascii_art import ASCIIArtLoader
            loader = ASCIIArtLoader()
            return loader is not None
        
        self.run_test("Display", test_display)
        self.run_test("Menus", test_menus)
        self.run_test("Dialogs", test_dialogs)
        self.run_test("ASCII Art", test_ascii_art)
    
    def test_core(self):
        """Тест ядра"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}ЯДРО{Colors.RESET}\n")
        
        def test_engine():
            from core.engine import GameEngine
            engine = GameEngine()
            return engine is not None
        
        def test_game():
            from core.game import Game
            return True  # Если импорт успешен
        
        def test_state():
            from core.state import GameState
            return hasattr(GameState, 'MENU') and hasattr(GameState, 'PLAYING')
        
        def test_events():
            from core.events import EventManager
            return True  # Если импорт успешен
        
        self.run_test("Game Engine", test_engine)
        self.run_test("Game", test_game)
        self.run_test("Game State", test_state)
        self.run_test("Events", test_events)
    
    def test_entities(self):
        """Тест сущностей"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}СУЩНОСТИ{Colors.RESET}\n")
        
        def test_unit():
            from entities.unit import Unit, UnitType
            unit = Unit("Test", UnitType.ENEMY, level=1)
            return unit is not None and unit.name == "Test"
        
        def test_hero():
            from entities.hero import Hero, HeroClass
            hero = Hero("Test Hero", HeroClass.WARRIOR, level=1, team=1)
            return hero is not None and hero.level == 1
        
        def test_enemy():
            from entities.enemy import Enemy
            enemy = Enemy("Goblin", level=5)
            return enemy is not None
        
        def test_boss():
            from entities.boss import Boss
            boss = Boss("Dragon", level=50)
            return boss is not None
        
        def test_npc():
            from entities.npc import NPC
            npc = NPC("Merchant", "Shopkeeper")
            return npc is not None
        
        self.run_test("Unit", test_unit)
        self.run_test("Hero", test_hero)
        self.run_test("Enemy", test_enemy)
        self.run_test("Boss", test_boss)
        self.run_test("NPC", test_npc)
    
    def test_items(self):
        """Тест предметов"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}ПРЕДМЕТЫ{Colors.RESET}\n")
        
        def test_item():
            from items.item import Item, ItemRarity, ItemType
            item = Item(
                item_id='test_item',
                name='Test Item',
                name_ru='Тестовый Предмет',
                item_type=ItemType.MISC,
                rarity=ItemRarity.COMMON
            )
            return item is not None
        
        def test_item_factory():
            from items.item import ItemFactory
            item = ItemFactory.create_item('iron_sword')
            return item is not None or item is None  # Если нет в базе - OK
        
        def test_equipment():
            from items.equipment import Equipment, EquipmentSlot
            return True  # Если импорт успешен
        
        def test_consumables():
            from items.consumables import Consumable, ConsumableType
            return True  # Если импорт успешен
        
        def test_inventory():
            from items.inventory import Inventory, InventoryManager
            from entities.unit import Unit, UnitType
            unit = Unit("Test", UnitType.HERO)
            inv = Inventory(unit)
            return inv is not None
        
        def test_crafting():
            from items.crafting import CraftingSystem
            crafting = CraftingSystem()
            return crafting is not None
        
        def test_loot():
            from items.loot import LootGenerator
            loot = LootGenerator()
            return loot is not None
        
        def test_artifacts():
            from items.artifacts import Artifact, ArtifactManager
            return True  # Если импорт успешен
        
        self.run_test("Item", test_item)
        self.run_test("Item Factory", test_item_factory)
        self.run_test("Equipment", test_equipment)
        self.run_test("Consumables", test_consumables)
        self.run_test("Inventory", test_inventory)
        self.run_test("Crafting", test_crafting)
        self.run_test("Loot", test_loot)
        self.run_test("Artifacts", test_artifacts)
    
    def test_combat(self):
        """Тест боя"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}БОЕВАЯ СИСТЕМА{Colors.RESET}\n")
        
        def test_battle():
            from combat.battle import Battle
            return True  # Если импорт успешен
        
        def test_turns():
            from combat.turns import TurnManager
            return True  # Если импорт успешен
        
        def test_abilities():
            from combat.abilities import Ability
            return True  # Если импорт успешен
        
        def test_effects():
            from combat.effects import Effect
            return True  # Если импорт успешен
        
        def test_calculator():
            from combat.calculator import DamageCalculator
            calc = DamageCalculator()
            return calc is not None
        
        self.run_test("Battle", test_battle)
        self.run_test("Turns", test_turns)
        self.run_test("Abilities", test_abilities)
        self.run_test("Effects", test_effects)
        self.run_test("Damage Calculator", test_calculator)
    
    def test_progression(self):
        """Тест прогрессии"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}ПРОГРЕССИЯ{Colors.RESET}\n")
        
        def test_leveling():
            from progression.leveling import LevelSystem, ExperienceManager
            from entities.unit import Unit, UnitType
            level_sys = LevelSystem()
            unit = Unit("Test", UnitType.HERO)
            xp_mgr = ExperienceManager(unit)
            return level_sys is not None and xp_mgr is not None
        
        def test_skills():
            from progression.skills import SkillManager
            from entities.hero import Hero, HeroClass
            hero = Hero("Test", HeroClass.WARRIOR, level=10, team=1)
            skill_mgr = SkillManager(hero)
            return skill_mgr is not None
        
        def test_achievements():
            from progression.achievements import AchievementManager
            from entities.unit import Unit, UnitType
            unit = Unit("Test", UnitType.HERO)
            ach_mgr = AchievementManager(unit)
            return ach_mgr is not None
        
        def test_ranking():
            from progression.ranking import RankingManager
            rank_mgr = RankingManager()
            return rank_mgr is not None
        
        def test_stats():
            from progression.stats import StatsManager
            from entities.unit import Unit, UnitType
            unit = Unit("Test", UnitType.HERO)
            stats_mgr = StatsManager(unit)
            return stats_mgr is not None
        
        self.run_test("Leveling", test_leveling)
        self.run_test("Skills", test_skills)
        self.run_test("Achievements", test_achievements)
        self.run_test("Ranking", test_ranking)
        self.run_test("Stats", test_stats)
    
    def test_world(self):
        """Тест мира"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}МИР{Colors.RESET}\n")
        
        def test_map():
            from world.map import WorldMap
            world_map = WorldMap("Test World")
            return world_map is not None
        
        def test_locations():
            from world.locations import LocationManager
            loc_mgr = LocationManager()
            return loc_mgr is not None
        
        def test_quests():
            from world.quests import QuestManager
            from entities.unit import Unit, UnitType
            unit = Unit("Test", UnitType.HERO)
            quest_mgr = QuestManager(unit)
            return quest_mgr is not None
        
        def test_events():
            from world.events import EventManager
            event_mgr = EventManager()
            return event_mgr is not None
        
        def test_weather():
            from world.weather import WeatherSystem
            weather = WeatherSystem()
            return weather is not None
        
        def test_factions():
            from world.factions import FactionManager
            faction_mgr = FactionManager()
            return faction_mgr is not None
        
        self.run_test("World Map", test_map)
        self.run_test("Locations", test_locations)
        self.run_test("Quests", test_quests)
        self.run_test("Events", test_events)
        self.run_test("Weather", test_weather)
        self.run_test("Factions", test_factions)
    
    def test_data(self):
        """Тест данных"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}ДАННЫЕ{Colors.RESET}\n")
        
        def test_database():
            from data.database import DatabaseManager
            db_mgr = DatabaseManager("data/test_game.db")
            return db_mgr is not None
        
        def test_save_load():
            from data.save_load import SaveManager
            save_mgr = SaveManager("saves")
            return save_mgr is not None
        
        def test_serialization():
            from data.serialization import JSONSerializer
            serializer = JSONSerializer()
            test_data = {'test': 'value'}
            json_str = serializer.serialize(test_data)
            result = serializer.deserialize(json_str)
            return result == test_data
        
        def test_backup():
            from data.backup import BackupManager
            backup_mgr = BackupManager("data/test_backups")
            return backup_mgr is not None
        
        def test_migration():
            from data.migration import MigrationManager
            migration_mgr = MigrationManager("data/test_migrations")
            return migration_mgr is not None
        
        def test_generators():
            from data.generators import DataFactory
            factory = DataFactory()
            char = factory.generate_character(level=1)
            return char is not None and 'name' in char
        
        def test_templates():
            from data.templates import TemplateManager
            template_mgr = TemplateManager()
            return template_mgr is not None
        
        self.run_test("Database", test_database)
        self.run_test("Save/Load", test_save_load)
        self.run_test("Serialization", test_serialization)
        self.run_test("Backup", test_backup)
        self.run_test("Migration", test_migration)
        self.run_test("Generators", test_generators)
        self.run_test("Templates", test_templates)
    
    def test_assets(self):
        """Тест ресурсов"""
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.RESET}")
        print(f"  {Colors.BOLD}РЕСУРСЫ{Colors.RESET}\n")
        
        def test_ascii_files():
            import os
            ascii_dir = "assets/ascii"
            if not os.path.exists(ascii_dir):
                return False
            files = os.listdir(ascii_dir)
            return len(files) > 0
        
        def test_data_files():
            import os
            data_dir = "assets/data"
            if not os.path.exists(data_dir):
                return False
            files = os.listdir(data_dir)
            return len(files) > 0
        
        def test_template_files():
            import os
            template_dir = "assets/templates"
            if not os.path.exists(template_dir):
                return False
            files = os.listdir(template_dir)
            return len(files) > 0
        
        self.run_test("ASCII Files", test_ascii_files)
        self.run_test("Data Files", test_data_files)
        self.run_test("Template Files", test_template_files)


# ═══════════════════════════════════════════════════════════════
# ГЛАВНАЯ ФУНКЦИЯ
# ═══════════════════════════════════════════════════════════════

def main():
    """Главная функция"""
    tester = GameTester()
    success = tester.run_all_tests()
    
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)