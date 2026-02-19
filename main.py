#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
================================================================================
                    BATTLE HEROES: LEGENDS ARENA
                         Главный файл запуска
                         Версия 1.0.0
================================================================================
"""

import sys
import os
import time
import json

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ═══════════════════════════════════════════════════════════════
# ИМПОРТЫ
# ═══════════════════════════════════════════════════════════════

from config import CONFIG

from ui.colors import Colors, bold, colorize
from ui.display import GameDisplay
from ui.menus import Menu, MenuItem

from utils.logger import GameLogger
from utils.randomizers import Randomizer
from utils.ascii_art import ASCIIArtLoader

from data.database import DatabaseManager
from data.save_load import SaveManager
from data.templates import TemplateManager
from data.generators import DataFactory

from core.engine import GameEngine
from core.game import Game
from core.state import GameState

from entities.hero import Hero, HeroClass

from items.inventory import Inventory, InventoryManager
from items.shop import TradeSystem

from world.map import WorldMap
from world.locations import LocationManager
from world.quests import QuestManager
from world.factions import FactionManager
from world.weather import WeatherSystem

from progression.leveling import ExperienceManager
from progression.skills import SkillManager
from progression.achievements import AchievementManager


# ═══════════════════════════════════════════════════════════════
# КЛАСС ИГРЫ
# ═══════════════════════════════════════════════════════════════

class BattleHeroes:
    """
    Главный класс игры
    
    Управляет всеми системами и игровым циклом
    """
    
    def __init__(self):
        """Инициализация игры"""
        self.running = False
        self.game_state = GameState.MENU
        
        # Менеджеры
        self.logger = None
        self.display = None
        self.ascii_loader = None
        
        # Системы
        self.db_manager = None
        self.save_manager = None
        self.template_manager = None
        self.data_factory = None
        
        # Игровые системы
        self.game_engine = None
        self.game = None
        self.world_map = None
        self.location_manager = None
        self.trade_system = None
        self.weather_system = None
        self.faction_manager = None
        
        # Игрок
        self.player = None
        self.hero = None
        self.inventory_manager = None
        self.xp_manager = None
        self.skill_manager = None
        self.achievement_manager = None
        self.quest_manager = None
        
        # Настройки
        self.debug_mode = False
        self.safe_mode = False
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' BATTLE HEROES: LEGENDS ARENA '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
    
    def initialize(self):
        """Инициализация всех систем"""
        try:
            # Логгер
            print(f"  {Colors.YELLOW}Инициализация систем...{Colors.RESET}\n")
            
            self.logger = GameLogger.get_instance()
            self.logger.info("Игра запускается", "MAIN")
            print(f"  {Colors.GREEN}✓{Colors.RESET} Логгер")
            
            # Дисплей
            self.display = GameDisplay()
            self.display.clear()
            print(f"  {Colors.GREEN}✓{Colors.RESET} Дисплей")
            
            # ASCII арт
            self.ascii_loader = ASCIIArtLoader()
            print(f"  {Colors.GREEN}✓{Colors.RESET} ASCII Art Loader")
            
            # База данных
            self.db_manager = DatabaseManager("data/game.db")
            if not self.db_manager.initialize():
                print(f"  {Colors.RED}✗{Colors.RESET} Ошибка инициализации БД")
                return False
            print(f"  {Colors.GREEN}✓{Colors.RESET} База данных")
            
            # Сохранения
            self.save_manager = SaveManager("saves")
            print(f"  {Colors.GREEN}✓{Colors.RESET} Система сохранений")
            
            # Шаблоны
            self.template_manager = TemplateManager()
            print(f"  {Colors.GREEN}✓{Colors.RESET} Шаблоны")
            
            # Генераторы
            self.data_factory = DataFactory()
            print(f"  {Colors.GREEN}✓{Colors.RESET} Генераторы данных")
            
            # Карта мира
            self.world_map = WorldMap("Legends Arena")
            self._initialize_world_map()
            print(f"  {Colors.GREEN}✓{Colors.RESET} Карта мира")
            
            # Локации
            self.location_manager = LocationManager()
            print(f"  {Colors.GREEN}✓{Colors.RESET} Локации")
            
            # Торговая система
            self.trade_system = TradeSystem()
            print(f"  {Colors.GREEN}✓{Colors.RESET} Торговая система")
            
            # Погода
            self.weather_system = WeatherSystem()
            print(f"  {Colors.GREEN}✓{Colors.RESET} Погода")
            
            # Фракции
            self.faction_manager = FactionManager()
            print(f"  {Colors.GREEN}✓{Colors.RESET} Фракции")
            
            # Игровой движок
            self.game_engine = GameEngine()
            print(f"  {Colors.GREEN}✓{Colors.RESET} Игровой движок")
            
            self.logger.info("Все системы инициализированы успешно", "MAIN")
            
            print(f"\n  {Colors.GREEN}✓ Все системы готовы!{Colors.RESET}\n")
            
            return True
            
        except Exception as e:
            print(f"\n  {Colors.RED}✗ Ошибка инициализации: {e}{Colors.RESET}\n")
            self.logger.error(f"Ошибка инициализации: {e}", "MAIN")
            return False
    
    def _initialize_world_map(self):
        """Инициализировать карту мира"""
        from world.map import MapRegion, RegionType, DangerLevel, Waypoint
        
        # Стартовый регион
        starter_region = MapRegion(
            region_id='starter',
            name='Starter Valley',
            name_ru='Долина Новичков',
            region_type=RegionType.STARTER,
            danger_level=DangerLevel.SAFE,
            min_level=1,
            max_level=10,
            size_x=100,
            size_y=100,
            description_ru='Безопасная стартовая зона',
            icon='🏞️',
        )
        
        self.world_map.add_region(starter_region)
        self.world_map.discover_region('starter')
        
        # Стартовая точка
        starter_waypoint = Waypoint(
            waypoint_id='starter_town',
            name='Starter Town',
            name_ru='Стартовый Город',
            x=50,
            y=50,
            region_id='starter',
            unlocked=True,
            travel_cost=0,
        )
        
        self.world_map.add_waypoint(starter_waypoint)
    
    def show_title_screen(self):
        """Показать заглавный экран"""
        self.display.clear()
        
        # Загрузка ASCII арта
        title_art = self.ascii_loader.load('title.txt')
        
        print(f"\n{Colors.GOLD}{title_art}{Colors.RESET}\n")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.DIM}{'Нажмите ENTER для начала игры':^70}{Colors.RESET}")
        print(f"{Colors.DIM}{'Нажмите Q для выхода':^70}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        input()
    
    def show_main_menu(self):
        self.display.clear()
        
        # Создаём меню с правильным API
        menu = Menu(title="Главное меню", subtitle="Выберите действие", color=Colors.CYAN)
        
        # Добавляем элементы
        menu.add_item("Новая игра", action=self.start_new_game, icon="🎮", shortcut="1")
        menu.add_item("Загрузить игру", action=self.load_game, icon="📂", shortcut="2")
        menu.add_item("Настройки", action=self.show_settings, icon="⚙️", shortcut="3")
        menu.add_item("О игре", action=self.show_about, icon="ℹ️", shortcut="4")
        menu.add_item("Выход", action=self.quit_game, icon="🚪", shortcut="5")
        
        # Отображаем
        menu.display()
        
        # Получаем выбор
        choice = menu.get_choice()
    
        # Выполняем действие
        if choice:
            for item in menu.items:
                if item.shortcut == choice:
                    if item.action:
                        item.action()
                        return choice
        
        return choice
    
    def start_new_game(self):
        """Начать новую игру"""
        self.display.clear()
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' СОЗДАНИЕ ПЕРСОНАЖА '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        # Ввод имени
        name = input(f"  {Colors.YELLOW}Введите имя героя:{Colors.RESET} ").strip()
        if not name:
            name = "Герой"
        
        # Выбор класса
        print(f"\n  {Colors.YELLOW}Выберите класс:{Colors.RESET}\n")
        print(f"    1. {Colors.YELLOW}⚔️  Воин{Colors.RESET}     - Мастер ближнего боя, танк")
        print(f"    2. {Colors.PURPLE}🔮  Маг{Colors.RESET}       - Мощная магия, низкая защита")
        print(f"    3. {Colors.GREEN}🏹  Лучник{Colors.RESET}    - Дальнобойные атаки, криты")
        print(f"    4. {Colors.SILVER}🗡️  Ассасин{Colors.RESET}  - Скрытность, мгновенные убийства")
        print(f"    5. {Colors.GOLD}✝️  Паладин{Colors.RESET}   - Лечение + защита, поддержка")
        print(f"    6. {Colors.LIME}🌿  Друид{Colors.RESET}     - Превращения, природа")
        print(f"    7. {Colors.MAGENTA}💀  Некромант{Colors.RESET} - Призыв нежити, проклятия")
        print(f"    8. {Colors.PINK}🎵  Бард{Colors.RESET}      - Баффы, дебаффы, мораль")
        
        class_choice = input(f"\n  {Colors.YELLOW}Ваш выбор (1-8):{Colors.RESET} ").strip()
        
        class_map = {
            '1': HeroClass.WARRIOR,
            '2': HeroClass.MAGE,
            '3': HeroClass.ARCHER,
            '4': HeroClass.ASSASSIN,   # ← ИСПРАВЛЕНО: ASSASSIN вместо ROGUE
            '5': HeroClass.PALADIN,
            '6': HeroClass.DRUID,
            '7': HeroClass.NECROMANCER, # ← ДОБАВЛЕНО: Некромант
            '8': HeroClass.BARD,         # ← ДОБАВЛЕНО: Бард
        }

        hero_class = class_map.get(class_choice, HeroClass.WARRIOR)
        
        # Создание героя
        self.hero = Hero(name, hero_class, level=1, team=1)
        
        # Инициализация менеджеров игрока
        self.inventory_manager = InventoryManager(self.hero)
        self.xp_manager = ExperienceManager(self.hero)
        self.skill_manager = SkillManager(self.hero)
        self.achievement_manager = AchievementManager(self.hero)
        self.quest_manager = QuestManager(self.hero)
        
        # Стартовые предметы
        self._give_starter_items(hero_class)
        
        print(f"\n  {Colors.GREEN}✓ Герой создан!{Colors.RESET}")
        print(f"  Имя: {Colors.GOLD}{self.hero.name}{Colors.RESET}")
        print(f"  Класс: {Colors.GOLD}{hero_class.name}{Colors.RESET}")
        print(f"  Уровень: {Colors.GREEN}1{Colors.RESET}\n")
        
        input(f"  {Colors.DIM}Нажмите ENTER для продолжения...{Colors.RESET}")
        
        # Начало игры
        self.game = Game(self.hero)
        self.game_state = GameState.PLAYING
        self.running = True
        
        self.logger.info(f"Новая игра начата: {name} ({hero_class.name})", "MAIN")
    
    def _give_starter_items(self, hero_class):
        """Выдать стартовые предметы"""
        from items.item import ItemFactory
        
        # Зелья
        health_potion = ItemFactory.create_item('health_potion')
        if health_potion:
            health_potion.stack_count = 5
            self.inventory_manager.add_item(health_potion)
        
        # Оружие по классу
        if hero_class == HeroClass.WARRIOR:
            weapon = ItemFactory.create_item('iron_sword')
        elif hero_class == HeroClass.MAGE:
            weapon = ItemFactory.create_item('wooden_staff')
        elif hero_class == HeroClass.ARCHER:
            weapon = ItemFactory.create_item('wooden_bow')
        else:
            weapon = ItemFactory.create_item('iron_sword')
        
        if weapon:
            self.inventory_manager.add_item(weapon)
        
        # Броня
        armor = ItemFactory.create_item('cloth_armor')
        if armor:
            self.inventory_manager.add_item(armor)
    
    def load_game(self):
        """Загрузить игру"""
        self.display.clear()
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' ЗАГРУЗКА ИГРЫ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        # Показать доступные сохранения
        slots = self.save_manager.get_all_slots()
        
        for slot in slots:
            if slot.is_occupied and slot.save_info:
                info = slot.save_info
                print(f"  {Colors.GREEN}[{slot.slot_number}]{Colors.RESET} {info.character_name} "
                      f"(Ур. {info.character_level} {info.character_class}) - "
                      f"{info.created_date}")
            else:
                print(f"  {Colors.DIM}[{slot.slot_number}] Пусто{Colors.RESET}")
        
        print()
        
        slot_number = input(f"  {Colors.YELLOW}Выберите слот (0-9):{Colors.RESET} ").strip()
        
        if slot_number.isdigit():
            slot_number = int(slot_number)
            success, data, reason = self.save_manager.load_game(slot_number)
            
            if success and data:
                # Загрузка данных
                self._load_game_data(data)
                print(f"\n  {Colors.GREEN}✓ Игра загружена!{Colors.RESET}\n")
                self.game_state = GameState.PLAYING
                self.running = True
            else:
                print(f"\n  {Colors.RED}✗ Ошибка загрузки: {reason}{Colors.RESET}\n")
        else:
            print(f"\n  {Colors.RED}✗ Неверный номер слота{Colors.RESET}\n")
        
        input(f"  {Colors.DIM}Нажмите ENTER для продолжения...{Colors.RESET}")
    
    def _load_game_data(self, data):
        """Загрузить данные игры"""
        # Восстановление героя
        char_data = data.get('character', {})
        self.hero = Hero(
            char_data.get('name', 'Герой'),
            HeroClass[char_data.get('class', 'WARRIOR')],
            level=char_data.get('level', 1),
            team=1
        )
        
        # Восстановление прогресса
        self.xp_manager = ExperienceManager(self.hero)
        self.xp_manager.from_dict(data.get('progression', {}))
        
        self.skill_manager = SkillManager(self.hero)
        self.skill_manager.from_dict(data.get('skills', {}))
        
        self.inventory_manager = InventoryManager(self.hero)
        self.inventory_manager.from_dict(data.get('inventory', {}))
        
        self.logger.info(f"Игра загружена из слота", "MAIN")
    
    def show_settings(self):
        """Показать настройки"""
        self.display.clear()
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' НАСТРОЙКИ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        print(f"  1. Графика")
        print(f"  2. Звук")
        print(f"  3. Геймплей")
        print(f"  4. Управление")
        print(f"  0. Назад\n")
        
        choice = input(f"  {Colors.YELLOW}Выбор:{Colors.RESET} ").strip()
        
        if choice == '0':
            return
        
        print(f"\n  {Colors.DIM}Настройки в разработке...{Colors.RESET}\n")
        input(f"  {Colors.DIM}Нажмите ENTER для продолжения...{Colors.RESET}")
    
    def show_about(self):
        """Показать информацию об игре"""
        self.display.clear()
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' О ИГРЕ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        print(f"  {Colors.GOLD}Battle Heroes: Legends Arena{Colors.RESET}")
        print(f"  Версия: {CONFIG.get('GAME_VERSION', '1.0.0')}\n")
        
        print(f"  {Colors.YELLOW}Описание:{Colors.RESET}")
        print(f"  Эпическая консольная RPG с глубокими системами\n")
        
        print(f"  {Colors.YELLOW}Особенности:{Colors.RESET}")
        print(f"  • 6 классов персонажей")
        print(f"  • Пошаговая боевая система")
        print(f"  • 100 уровней развития")
        print(f"  • Сотни предметов и артефактов")
        print(f"  • Система крафта")
        print(f"  • Исследование мира\n")
        
        print(f"  {Colors.YELLOW}Управление:{Colors.RESET}")
        print(f"  • WASD / Стрелки - Перемещение")
        print(f"  • ENTER - Подтвердить")
        print(f"  • ESC - Назад / Меню")
        print(f"  • I - Инвентарь")
        print(f"  • C - Персонаж\n")
        
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        input(f"  {Colors.DIM}Нажмите ENTER для продолжения...{Colors.RESET}")
    
    def quit_game(self):
        """Выйти из игры"""
        print(f"\n  {Colors.YELLOW}Вы действительно хотите выйти? (y/n):{Colors.RESET} ", end='')
        choice = input().strip().lower()
        
        if choice == 'y':
            self.running = False
            self.game_state = GameState.EXIT
            return True
        
        return False
    
    def game_loop(self):
        """Игровой цикл"""
        while self.running:
            try:
                if self.game_state == GameState.PLAYING:
                    self._game_update()
                elif self.game_state == GameState.MENU:
                    self.show_main_menu()
                elif self.game_state == GameState.EXIT:
                    break
                    
            except KeyboardInterrupt:
                print(f"\n\n  {Colors.YELLOW}Игра прервана пользователем{Colors.RESET}\n")
                break
            except Exception as e:
                self.logger.error(f"Ошибка в игровом цикле: {e}", "MAIN")
                print(f"\n  {Colors.RED}✗ Ошибка: {e}{Colors.RESET}\n")
                
                if self.debug_mode:
                    import traceback
                    traceback.print_exc()
                
                break
    
    def _game_update(self):
        """Обновление игры"""
        if not self.hero:
            return
        
        self.display.clear()
        
        # Отображение статуса
        self._display_status()
        
        # Главное меню действий
        print(f"\n  {Colors.YELLOW}Действия:{Colors.RESET}\n")
        print(f"    1. Исследовать мир")
        print(f"    2. Инвентарь")
        print(f"    3. Персонаж")
        print(f"    4. Квесты")
        print(f"    5. Сохранить")
        print(f"    6. Настройки")
        print(f"    0. В главное меню\n")
        
        choice = input(f"  {Colors.YELLOW}Ваш выбор:{Colors.RESET} ").strip()
        
        if choice == '1':
            self._explore_world()
        elif choice == '2':
            self._show_inventory()
        elif choice == '3':
            self._show_character()
        elif choice == '4':
            self._show_quests()
        elif choice == '5':
            self._save_game()
        elif choice == '6':
            self.show_settings()
        elif choice == '0':
            self.game_state = GameState.MENU
            self.running = False
    
    def _display_status(self):
        """Отобразить статус игрока"""
        if not self.hero:
            return
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"  {Colors.GOLD}{self.hero.name}{Colors.RESET} | "
              f"Ур. {Colors.GREEN}{self.hero.level}{Colors.RESET} | "
              f"{Colors.BLUE}{self.hero.hero_class.name}{Colors.RESET} | "
              f"💰 {Colors.YELLOW}{self.hero.gold}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        
        # HP бар
        hp_percent = (self.hero.current_hp / self.hero.max_hp * 100) if self.hero.max_hp > 0 else 0
        hp_bar = self._create_bar(hp_percent, 30)
        print(f"\n  HP: [{Colors.GREEN}{hp_bar}{Colors.RESET}] {self.hero.current_hp}/{self.hero.max_hp}")
        
        # XP бар
        if self.xp_manager:
            xp_percent = self.xp_manager.get_percent_to_next_level()
            xp_bar = self._create_bar(xp_percent, 30)
            print(f"  XP: [{Colors.CYAN}{xp_bar}{Colors.RESET}] {xp_percent:.1f}%")
    
    def _create_bar(self, percent: float, length: int = 30) -> str:
        """Создать полосу прогресса"""
        filled = int(length * percent / 100)
        return "█" * filled + "░" * (length - filled)
    
    def _explore_world(self):
        """Исследовать мир"""
        self.display.clear()
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' ИССЛЕДОВАНИЕ МИРА '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        print(f"  Вы находитесь в: {Colors.GOLD}Долина Новичков{Colors.RESET}\n")
        print(f"  {Colors.DIM}Исследование в разработке...{Colors.RESET}\n")
        
        # Генерация случайного события
        event_chance = self.data_factory.randomizer.random_float(0, 1)
        
        if event_chance < 0.3:
            print(f"  {Colors.YELLOW}Вы нашли сундук!{Colors.RESET}")
        elif event_chance < 0.6:
            print(f"  {Colors.RED}На вас напал враг!{Colors.RESET}")
        else:
            print(f"  {Colors.GREEN}Путь чист.{Colors.RESET}")
        
        print()
        input(f"  {Colors.DIM}Нажмите ENTER для продолжения...{Colors.RESET}")
    
    def _show_inventory(self):
        """Показать инвентарь"""
        self.display.clear()
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' ИНВЕНТАРЬ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        if self.inventory_manager:
            self.inventory_manager.print_inventory()
        else:
            print(f"  {Colors.DIM}Инвентарь пуст{Colors.RESET}\n")
        
        input(f"  {Colors.DIM}Нажмите ENTER для продолжения...{Colors.RESET}")
    
    def _show_character(self):
        """Показать персонажа"""
        self.display.clear()
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' ПЕРСОНАЖ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        if self.hero:
            print(f"  {Colors.GOLD}Имя:{Colors.RESET} {self.hero.name}")
            print(f"  {Colors.GOLD}Класс:{Colors.RESET} {self.hero.hero_class.name}")
            print(f"  {Colors.GOLD}Уровень:{Colors.RESET} {self.hero.level}")
            print(f"  {Colors.GOLD}HP:{Colors.RESET} {self.hero.current_hp}/{self.hero.max_hp}")
            print(f"  {Colors.GOLD}Золото:{Colors.RESET} {self.hero.gold}")
            
            if self.hero.current_stats:
                print(f"\n  {Colors.YELLOW}Характеристики:{Colors.RESET}")
                print(f"    Сила: {self.hero.current_stats.strength}")
                print(f"    Ловкость: {self.hero.current_stats.agility}")
                print(f"    Интеллект: {self.hero.current_stats.intelligence}")
        
        print()
        input(f"  {Colors.DIM}Нажмите ENTER для продолжения...{Colors.RESET}")
    
    def _show_quests(self):
        """Показать квесты"""
        self.display.clear()
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' КВЕСТЫ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        if self.quest_manager:
            self.quest_manager.print_quests()
        else:
            print(f"  {Colors.DIM}Нет активных квестов{Colors.RESET}\n")
        
        input(f"  {Colors.DIM}Нажмите ENTER для продолжения...{Colors.RESET}")
    
    def _save_game(self):
        """Сохранить игру"""
        self.display.clear()
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' СОХРАНЕНИЕ ИГРЫ '.center(70)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        
        slot_number = input(f"  {Colors.YELLOW}Номер слота (0-9):{Colors.RESET} ").strip()
        
        if slot_number.isdigit():
            slot_number = int(slot_number)
            
            # Подготовка данных для сохранения
            game_data = {
                'character': {
                    'name': self.hero.name,
                    'class': self.hero.hero_class.name,
                    'level': self.hero.level,
                    'stats': self.hero.current_stats.to_dict() if hasattr(self.hero.current_stats, 'to_dict') else {},
                },
                'progression': self.xp_manager.to_dict() if self.xp_manager else {},
                'skills': self.skill_manager.to_dict() if self.skill_manager else {},
                'inventory': self.inventory_manager.to_dict() if self.inventory_manager else {},
                'quests': self.quest_manager.to_dict() if self.quest_manager else {},
                'location': 'Starter Valley',
                'playtime': int(time.time() - self.hero.created_at) if hasattr(self.hero, 'created_at') else 0,
            }
            
            success, reason = self.save_manager.save_game(game_data, slot_number)
            
            if success:
                print(f"\n  {Colors.GREEN}✓ Игра сохранена в слот {slot_number}!{Colors.RESET}\n")
            else:
                print(f"\n  {Colors.RED}✗ Ошибка сохранения: {reason}{Colors.RESET}\n")
        else:
            print(f"\n  {Colors.RED}✗ Неверный номер слота{Colors.RESET}\n")
        
        input(f"  {Colors.DIM}Нажмите ENTER для продолжения...{Colors.RESET}")
    
    def cleanup(self):
        """Очистка и закрытие"""
        print(f"\n  {Colors.YELLOW}Завершение работы...{Colors.RESET}\n")
        
        try:
            # Сохранение при выходе
            if self.hero and self.save_manager:
                print(f"  {Colors.DIM}Автосохранение...{Colors.RESET}")
            
            # Закрытие менеджеров
            if self.db_manager:
                self.db_manager.close()
            
            if self.save_manager:
                self.save_manager.close()
            
            if self.logger:
                self.logger.info("Игра завершена", "MAIN")
            
            print(f"  {Colors.GREEN}✓ Все системы закрыты{Colors.RESET}\n")
            
        except Exception as e:
            print(f"  {Colors.RED}✗ Ошибка при закрытии: {e}{Colors.RESET}\n")
    
    def run(self):
        """Запуск игры"""
        try:
            # Инициализация
            if not self.initialize():
                print(f"\n  {Colors.RED}✗ Не удалось инициализировать игру{Colors.RESET}\n")
                return False
            
            # Заглавный экран
            self.show_title_screen()

            self.running = True
            
            # Игровой цикл
            self.game_loop()
            
            # Очистка
            self.cleanup()
            
            return True
            
        except Exception as e:
            print(f"\n  {Colors.RED}✗ Критическая ошибка: {e}{Colors.RESET}\n")
            self.logger.error(f"Критическая ошибка: {e}", "MAIN")
            
            import traceback
            traceback.print_exc()
            
            return False


# ═══════════════════════════════════════════════════════════════
# ТОЧКА ВХОДА
# ═══════════════════════════════════════════════════════════════

def main():
    """Точка входа в игру"""
    print(f"\n{Colors.GOLD}{'═' * 70}{Colors.RESET}")
    print(f"{Colors.GOLD}{Colors.BOLD}{' BATTLE HEROES: LEGENDS ARENA '.center(70)}{Colors.RESET}")
    print(f"{Colors.GOLD}{'═' * 70}{Colors.RESET}\n")
    
    # Создание и запуск игры
    game = BattleHeroes()
    success = game.run()
    
    # Выход
    if success:
        print(f"  {Colors.GREEN}Спасибо за игру!{Colors.RESET}\n")
    else:
        print(f"  {Colors.RED}Игра завершилась с ошибкой{Colors.RESET}\n")
    
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)