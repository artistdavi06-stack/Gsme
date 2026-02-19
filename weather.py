# world/weather.py
"""
Система погоды
Динамическая погода в мире игры

Функционал:
- Типы погоды (ясно, дождь, снег, и т.д.)
- Сезонные изменения
- Влияние на геймплей
- Визуальные эффекты
- Звуковые эффекты
- Региональная погода
- Экстремальные условия
"""

import time
import random
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum, auto
from dataclasses import dataclass, field

from config import CONFIG
from utils.logger import GameLogger
from utils.randomizers import Randomizer
from ui.colors import Colors, bold, colorize


# ═══════════════════════════════════════════════════════════════
# ТИПЫ ПОГОДЫ
# ═══════════════════════════════════════════════════════════════

class WeatherType(Enum):
    """Типы погоды"""
    CLEAR = auto()          # Ясно
    SUNNY = auto()          # Солнечно
    CLOUDY = auto()         # Облачно
    OVERCAST = auto()       # Пасмурно
    RAIN = auto()           # Дождь
    HEAVY_RAIN = auto()     # Сильный дождь
    STORM = auto()          # Гроза
    SNOW = auto()           # Снег
    HEAVY_SNOW = auto()     # Сильный снег
    BLIZZARD = auto()       # Метель
    FOG = auto()            # Туман
    DENSE_FOG = auto()      # Густой туман
    SANDSTORM = auto()      # Песчаная буря
    ASH = auto()            # Пепел
    AURORA = auto()         # Северное сияние
    ECLIPSE = auto()        # Затмение
    METEOR_SHOWER = auto()  # Метеоритный дождь
    MAGICAL = auto()        # Магическая погода
    
    @property
    def name_ru(self) -> str:
        names = {
            WeatherType.CLEAR: 'Ясно',
            WeatherType.SUNNY: 'Солнечно',
            WeatherType.CLOUDY: 'Облачно',
            WeatherType.OVERCAST: 'Пасмурно',
            WeatherType.RAIN: 'Дождь',
            WeatherType.HEAVY_RAIN: 'Сильный дождь',
            WeatherType.STORM: 'Гроза',
            WeatherType.SNOW: 'Снег',
            WeatherType.HEAVY_SNOW: 'Сильный снег',
            WeatherType.BLIZZARD: 'Метель',
            WeatherType.FOG: 'Туман',
            WeatherType.DENSE_FOG: 'Густой туман',
            WeatherType.SANDSTORM: 'Песчаная буря',
            WeatherType.ASH: 'Пепел',
            WeatherType.AURORA: 'Северное сияние',
            WeatherType.ECLIPSE: 'Затмение',
            WeatherType.METEOR_SHOWER: 'Метеоритный дождь',
            WeatherType.MAGICAL: 'Магическая погода',
        }
        return names.get(self, 'Неизвестно')
    
    @property
    def icon(self) -> str:
        icons = {
            WeatherType.CLEAR: '🌙',
            WeatherType.SUNNY: '☀️',
            WeatherType.CLOUDY: '⛅',
            WeatherType.OVERCAST: '☁️',
            WeatherType.RAIN: '🌧️',
            WeatherType.HEAVY_RAIN: '⛈️',
            WeatherType.STORM: '🌩️',
            WeatherType.SNOW: '🌨️',
            WeatherType.HEAVY_SNOW: '❄️',
            WeatherType.BLIZZARD: '🌪️',
            WeatherType.FOG: '🌫️',
            WeatherType.DENSE_FOG: '💨',
            WeatherType.SANDSTORM: '🏜️',
            WeatherType.ASH: '🌋',
            WeatherType.AURORA: '🌌',
            WeatherType.ECLIPSE: '🌑',
            WeatherType.METEOR_SHOWER: '☄️',
            WeatherType.MAGICAL: '✨',
        }
        return icons.get(self, '🌍')
    
    @property
    def visibility(self) -> float:
        """Видимость (0-1)"""
        visibility = {
            WeatherType.CLEAR: 1.0,
            WeatherType.SUNNY: 1.0,
            WeatherType.CLOUDY: 0.9,
            WeatherType.OVERCAST: 0.8,
            WeatherType.RAIN: 0.6,
            WeatherType.HEAVY_RAIN: 0.4,
            WeatherType.STORM: 0.3,
            WeatherType.SNOW: 0.5,
            WeatherType.HEAVY_SNOW: 0.3,
            WeatherType.BLIZZARD: 0.1,
            WeatherType.FOG: 0.4,
            WeatherType.DENSE_FOG: 0.1,
            WeatherType.SANDSTORM: 0.2,
            WeatherType.ASH: 0.3,
            WeatherType.AURORA: 1.0,
            WeatherType.ECLIPSE: 0.5,
            WeatherType.METEOR_SHOWER: 0.8,
            WeatherType.MAGICAL: 0.7,
        }
        return visibility.get(self, 1.0)


# ═══════════════════════════════════════════════════════════════
# СЕЗОНЫ
# ═══════════════════════════════════════════════════════════════

class Season(Enum):
    """Времена года"""
    SPRING = auto()         # Весна
    SUMMER = auto()         # Лето
    AUTUMN = auto()         # Осень
    WINTER = auto()         # Зима
    MAGICAL = auto()        # Магический сезон
    
    @property
    def name_ru(self) -> str:
        names = {
            Season.SPRING: 'Весна',
            Season.SUMMER: 'Лето',
            Season.AUTUMN: 'Осень',
            Season.WINTER: 'Зима',
            Season.MAGICAL: 'Магический',
        }
        return names.get(self, 'Неизвестно')
    
    @property
    def icon(self) -> str:
        icons = {
            Season.SPRING: '🌸',
            Season.SUMMER: '☀️',
            Season.AUTUMN: '🍂',
            Season.WINTER: '❄️',
            Season.MAGICAL: '✨',
        }
        return icons.get(self, '🌍')
    
    @property
    def duration_days(self) -> int:
        durations = {
            Season.SPRING: 30,
            Season.SUMMER: 30,
            Season.AUTUMN: 30,
            Season.WINTER: 30,
            Season.MAGICAL: 7,
        }
        return durations.get(self, 30)


# ═══════════════════════════════════════════════════════════════
# ЭФФЕКТЫ ПОГОДЫ
# ═══════════════════════════════════════════════════════════════

@dataclass
class WeatherEffect:
    """
    Эффект погоды
    
    Влияние погоды на геймплей
    """
    effect_id: str
    name: str
    name_ru: str
    stat_modifier: str = ""
    modifier_value: float = 0.0
    duration: int = 0
    applies_to: List[str] = field(default_factory=list)
    description: str = ""
    description_ru: str = ""
    
    def to_dict(self) -> Dict:
        return {
            'effect_id': self.effect_id,
            'name': self.name,
            'name_ru': self.name_ru,
            'stat_modifier': self.stat_modifier,
            'modifier_value': self.modifier_value,
            'duration': self.duration,
            'applies_to': self.applies_to,
        }


# ═══════════════════════════════════════════════════════════════
# БАЗА ДАННЫХ ПОГОДЫ
# ═══════════════════════════════════════════════════════════════

WEATHER_DATABASE = {
    'clear': {
        'weather_type': WeatherType.CLEAR,
        'name': 'Clear Sky',
        'name_ru': 'Ясное небо',
        'description': 'Perfect weather conditions',
        'description_ru': 'Идеальные погодные условия',
        'visibility': 1.0,
        'movement_speed': 1.0,
        'combat_bonus': 0.0,
        'gathering_bonus': 0.0,
        'sound_effect': 'night_ambience',
        'particle_effect': 'stars',
    },
    'sunny': {
        'weather_type': WeatherType.SUNNY,
        'name': 'Sunny',
        'name_ru': 'Солнечно',
        'description': 'Bright and warm',
        'description_ru': 'Ярко и тепло',
        'visibility': 1.0,
        'movement_speed': 1.0,
        'combat_bonus': 0.05,
        'gathering_bonus': 0.10,
        'sound_effect': 'day_ambience',
        'particle_effect': 'sunshine',
    },
    'rain': {
        'weather_type': WeatherType.RAIN,
        'name': 'Rain',
        'name_ru': 'Дождь',
        'description': 'Light rain falling',
        'description_ru': 'Легкий дождь',
        'visibility': 0.6,
        'movement_speed': 0.9,
        'combat_bonus': -0.05,
        'gathering_bonus': 0.0,
        'sound_effect': 'rain',
        'particle_effect': 'rain_drops',
        'effects': [
            {
                'effect_id': 'wet',
                'name': 'Wet',
                'name_ru': 'Мокрый',
                'stat_modifier': 'fire_resist',
                'modifier_value': -0.20,
                'duration': 300,
            },
        ],
    },
    'storm': {
        'weather_type': WeatherType.STORM,
        'name': 'Thunderstorm',
        'name_ru': 'Гроза',
        'description': 'Dangerous thunderstorm',
        'description_ru': 'Опасная гроза',
        'visibility': 0.3,
        'movement_speed': 0.8,
        'combat_bonus': -0.10,
        'gathering_bonus': -0.20,
        'sound_effect': 'thunder',
        'particle_effect': 'lightning',
        'dangerous': True,
        'damage_per_second': 5,
        'effects': [
            {
                'effect_id': 'lightning_strike',
                'name': 'Lightning Strike',
                'name_ru': 'Удар молнии',
                'stat_modifier': 'lightning_damage',
                'modifier_value': 0.50,
                'duration': 600,
            },
        ],
    },
    'snow': {
        'weather_type': WeatherType.SNOW,
        'name': 'Snow',
        'name_ru': 'Снег',
        'description': 'Gentle snowfall',
        'description_ru': 'Легкий снегопад',
        'visibility': 0.5,
        'movement_speed': 0.85,
        'combat_bonus': 0.0,
        'gathering_bonus': 0.0,
        'sound_effect': 'wind',
        'particle_effect': 'snowflakes',
        'effects': [
            {
                'effect_id': 'cold',
                'name': 'Cold',
                'name_ru': 'Холод',
                'stat_modifier': 'fire_resist',
                'modifier_value': 0.30,
                'duration': 300,
            },
        ],
    },
    'blizzard': {
        'weather_type': WeatherType.BLIZZARD,
        'name': 'Blizzard',
        'name_ru': 'Метель',
        'description': 'Deadly blizzard',
        'description_ru': 'Смертельная метель',
        'visibility': 0.1,
        'movement_speed': 0.5,
        'combat_bonus': -0.20,
        'gathering_bonus': -0.50,
        'sound_effect': 'blizzard',
        'particle_effect': 'heavy_snow',
        'dangerous': True,
        'damage_per_second': 10,
        'effects': [
            {
                'effect_id': 'freezing',
                'name': 'Freezing',
                'name_ru': 'Замерзание',
                'stat_modifier': 'ice_resist',
                'modifier_value': 0.50,
                'duration': 600,
            },
        ],
    },
    'fog': {
        'weather_type': WeatherType.FOG,
        'name': 'Fog',
        'name_ru': 'Туман',
        'description': 'Dense fog',
        'description_ru': 'Густой туман',
        'visibility': 0.4,
        'movement_speed': 0.9,
        'combat_bonus': -0.10,
        'gathering_bonus': 0.0,
        'sound_effect': 'quiet',
        'particle_effect': 'fog',
        'effects': [
            {
                'effect_id': 'disoriented',
                'name': 'Disoriented',
                'name_ru': 'Дезориентация',
                'stat_modifier': 'accuracy',
                'modifier_value': -0.20,
                'duration': 300,
            },
        ],
    },
    'magical': {
        'weather_type': WeatherType.MAGICAL,
        'name': 'Magical Storm',
        'name_ru': 'Магическая буря',
        'description': 'Arcane energies fill the air',
        'description_ru': 'Магическая энергия наполняет воздух',
        'visibility': 0.7,
        'movement_speed': 1.0,
        'combat_bonus': 0.15,
        'gathering_bonus': 0.25,
        'sound_effect': 'magical_ambience',
        'particle_effect': 'arcane_particles',
        'effects': [
            {
                'effect_id': 'mana_boost',
                'name': 'Mana Boost',
                'name_ru': 'Прилив маны',
                'stat_modifier': 'mana_regen',
                'modifier_value': 0.50,
                'duration': 600,
            },
        ],
    },
}


# ═══════════════════════════════════════════════════════════════
# КЛАСС ПОГОДЫ
# ═══════════════════════════════════════════════════════════════

@dataclass
class WeatherCondition:
    """
    Погодное условие
    
    Текущее состояние погоды
    """
    weather_type: WeatherType
    intensity: float = 1.0  # 0.0 - 1.0
    start_time: float = 0.0
    duration: int = 3600  # секунды
    temperature: int = 20  # Celsius
    humidity: int = 50  # Percent
    wind_speed: int = 0  # km/h
    wind_direction: str = "N"
    
    @property
    def time_remaining(self) -> float:
        """Оставшееся время"""
        if self.duration <= 0:
            return 0.0
        elapsed = time.time() - self.start_time
        return max(0.0, self.duration - elapsed)
    
    @property
    def is_active(self) -> bool:
        """Проверить активна ли погода"""
        return self.time_remaining > 0
    
    def to_dict(self) -> Dict:
        return {
            'weather_type': self.weather_type.name,
            'intensity': self.intensity,
            'start_time': self.start_time,
            'duration': self.duration,
            'temperature': self.temperature,
            'humidity': self.humidity,
            'wind_speed': self.wind_speed,
            'wind_direction': self.wind_direction,
        }


# ═══════════════════════════════════════════════════════════════
# СИСТЕМА ПОГОДЫ
# ═══════════════════════════════════════════════════════════════

class WeatherSystem:
    """
    Система погоды
    
    Управляет погодой в мире
    """
    
    def __init__(self):
        """Инициализация системы"""
        self.current_weather: Dict[str, WeatherCondition] = {}
        self.season: Season = Season.SPRING
        self.season_start_time: float = time.time()
        self.season_duration: int = 2592000  # 30 дней в секундах
        
        self.weather_history: List[Dict] = []
        self.region_weather: Dict[str, WeatherCondition] = {}
        
        self.logger = GameLogger.get_instance()
        self.randomizer = Randomizer.get_instance()
        
        self.logger.info("WeatherSystem инициализирована", "WORLD")
    
    def get_current_weather(self, region_id: str = "global") -> Optional[WeatherCondition]:
        """Получить текущую погоду"""
        return self.region_weather.get(region_id) or self.current_weather.get('global')
    
    def set_weather(self, 
                   weather_type: WeatherType,
                   region_id: str = "global",
                   duration: int = 3600,
                   intensity: float = 1.0):
        """
        Установить погоду
        
        Args:
            weather_type: Тип погоды
            region_id: ID региона
            duration: Длительность
            intensity: Интенсивность
        """
        condition = WeatherCondition(
            weather_type=weather_type,
            intensity=intensity,
            start_time=time.time(),
            duration=duration,
        )
        
        if region_id == "global":
            self.current_weather['global'] = condition
        else:
            self.region_weather[region_id] = condition
        
        # История
        self.weather_history.append({
            'weather_type': weather_type.name,
            'region': region_id,
            'start_time': time.time(),
            'duration': duration,
        })
        
        self.logger.info(f"Погода установлена: {weather_type.name_ru} в {region_id}", "WORLD")
    
    def update_weather(self):
        """Обновить погоду"""
        current_time = time.time()
        
        # Проверка глобальной погоды
        if 'global' in self.current_weather:
            condition = self.current_weather['global']
            if condition.time_remaining <= 0:
                del self.current_weather['global']
                self._generate_random_weather()
        
        # Проверка региональной погоды
        for region_id in list(self.region_weather.keys()):
            condition = self.region_weather[region_id]
            if condition.time_remaining <= 0:
                del self.region_weather[region_id]
        
        # Проверка сезона
        season_elapsed = current_time - self.season_start_time
        if season_elapsed >= self.season_duration:
            self._change_season()
    
    def _generate_random_weather(self):
        """Сгенерировать случайную погоду"""
        weather_types = list(WeatherType)
        weights = {
            WeatherType.CLEAR: 0.15,
            WeatherType.SUNNY: 0.25,
            WeatherType.CLOUDY: 0.20,
            WeatherType.OVERCAST: 0.10,
            WeatherType.RAIN: 0.10,
            WeatherType.SNOW: 0.05,
            WeatherType.FOG: 0.05,
            WeatherType.STORM: 0.03,
            WeatherType.HEAVY_RAIN: 0.02,
            WeatherType.HEAVY_SNOW: 0.02,
            WeatherType.BLIZZARD: 0.01,
            WeatherType.DENSE_FOG: 0.01,
            WeatherType.SANDSTORM: 0.005,
            WeatherType.ASH: 0.003,
            WeatherType.AURORA: 0.001,
            WeatherType.ECLIPSE: 0.0005,
            WeatherType.METEOR_SHOWER: 0.0003,
            WeatherType.MAGICAL: 0.0002,
        }
        
        # Выбор погоды с учетом весов
        weather_type = self.randomizer.weighted_choice(weather_types, weights)
        
        # Длительность
        duration = self.randomizer.random_int(1800, 7200)
        
        # Интенсивность
        intensity = self.randomizer.random_float(0.5, 1.0)
        
        self.set_weather(weather_type, duration=duration, intensity=intensity)
    
    def _change_season(self):
        """Сменить сезон"""
        seasons = list(Season)
        current_index = seasons.index(self.season)
        next_index = (current_index + 1) % len(seasons)
        
        self.season = seasons[next_index]
        self.season_start_time = time.time()
        
        self.logger.info(f"Сезон изменен на: {self.season.name_ru}", "WORLD")
        
        # Установка типичной погоды для сезона
        self._set_seasonal_weather()
    
    def _set_seasonal_weather(self):
        """Установить сезонную погоду"""
        seasonal_weather = {
            Season.SPRING: [WeatherType.SUNNY, WeatherType.RAIN, WeatherType.CLOUDY],
            Season.SUMMER: [WeatherType.SUNNY, WeatherType.CLEAR, WeatherType.STORM],
            Season.AUTUMN: [WeatherType.CLOUDY, WeatherType.RAIN, WeatherType.FOG],
            Season.WINTER: [WeatherType.SNOW, WeatherType.CLEAR, WeatherType.BLIZZARD],
            Season.MAGICAL: [WeatherType.MAGICAL, WeatherType.AURORA, WeatherType.METEOR_SHOWER],
        }
        
        weather_types = seasonal_weather.get(self.season, [WeatherType.SUNNY])
        weather_type = self.randomizer.choice(weather_types)
        
        duration = self.season_duration // 10
        self.set_weather(weather_type, duration=duration)
    
    def get_weather_effects(self, region_id: str = "global") -> List[WeatherEffect]:
        """Получить эффекты погоды"""
        condition = self.get_current_weather(region_id)
        
        if not condition:
            return []
        
        weather_data = WEATHER_DATABASE.get(condition.weather_type.name.lower(), {})
        effects_data = weather_data.get('effects', [])
        
        effects = []
        for effect_data in effects_data:
            effect = WeatherEffect(
                effect_id=effect_data.get('effect_id', ''),
                name=effect_data.get('name', ''),
                name_ru=effect_data.get('name_ru', ''),
                stat_modifier=effect_data.get('stat_modifier', ''),
                modifier_value=effect_data.get('modifier_value', 0.0),
                duration=effect_data.get('duration', 0),
            )
            effects.append(effect)
        
        return effects
    
    def apply_weather_effects(self, player: Any, region_id: str = "global"):
        """
        Применить эффекты погоды к игроку
        
        Args:
            player: Игрок
            region_id: ID региона
        """
        effects = self.get_weather_effects(region_id)
        
        for effect in effects:
            if hasattr(player, 'current_stats'):
                if hasattr(player.current_stats, effect.stat_modifier):
                    current = getattr(player.current_stats, effect.stat_modifier)
                    new_value = current * (1 + effect.modifier_value)
                    setattr(player.current_stats, effect.stat_modifier, new_value)
    
    def get_statistics(self) -> Dict:
        """Получить статистику"""
        return {
            'current_season': self.season.name,
            'season_duration_remaining': self.season_duration - (time.time() - self.season_start_time),
            'active_weather_regions': len(self.region_weather) + (1 if 'global' in self.current_weather else 0),
            'weather_history_count': len(self.weather_history),
        }
    
    def print_weather(self, region_id: str = "global"):
        """Вывести погоду"""
        condition = self.get_current_weather(region_id)
        
        print(f"\n{Colors.CYAN}{'═' * 60}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{' ПОГОДА '.center(60)}{Colors.RESET}")
        print(f"{Colors.CYAN}{'═' * 60}{Colors.RESET}\n")
        
        if condition:
            weather_type = condition.weather_type
            print(f"  {weather_type.icon} {weather_type.name_ru}")
            print(f"  Интенсивность: {condition.intensity*100:.0f}%")
            print(f"  Температура: {condition.temperature}°C")
            print(f"  Влажность: {condition.humidity}%")
            print(f"  Ветер: {condition.wind_speed} км/ч {condition.wind_direction}")
            print(f"  Видимость: {weather_type.visibility*100:.0f}%")
            print(f"  Осталось: {int(condition.time_remaining // 60)} мин")
        else:
            print(f"  {Colors.DIM}Погода не установлена{Colors.RESET}")
        
        print(f"\n  {Colors.YELLOW}Сезон:{Colors.RESET} {self.season.icon} {self.season.name_ru}")
        
        print(f"\n{Colors.CYAN}{'═' * 60}{Colors.RESET}\n")
    
    def to_dict(self) -> Dict:
        """Сериализовать"""
        return {
            'current_weather': {k: v.to_dict() for k, v in self.current_weather.items()},
            'region_weather': {k: v.to_dict() for k, v in self.region_weather.items()},
            'season': self.season.name,
            'season_start_time': self.season_start_time,
            'weather_history': self.weather_history[-100:],
        }
    
    def from_dict(self, data: Dict):
        """Десериализовать"""
        self.season = Season[data.get('season', 'SPRING')]
        self.season_start_time = data.get('season_start_time', time.time())
        
        for region_id, weather_data in data.get('current_weather', {}).items():
            self.current_weather[region_id] = WeatherCondition(
                weather_type=WeatherType[weather_data.get('weather_type', 'CLEAR')],
                intensity=weather_data.get('intensity', 1.0),
                start_time=weather_data.get('start_time', time.time()),
                duration=weather_data.get('duration', 3600),
            )
        
        for region_id, weather_data in data.get('region_weather', {}).items():
            self.region_weather[region_id] = WeatherCondition(
                weather_type=WeatherType[weather_data.get('weather_type', 'CLEAR')],
                intensity=weather_data.get('intensity', 1.0),
                start_time=weather_data.get('start_time', time.time()),
                duration=weather_data.get('duration', 3600),
            )
        
        self.weather_history = data.get('weather_history', [])


# ═══════════════════════════════════════════════════════════════
# ТЕСТИРОВАНИЕ
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    from ui.colors import Colors, bold, colorize
    from entities.unit import Unit, UnitType
    
    print("\n" + "=" * 70)
    print(bold(colorize("🌤️ WEATHER SYSTEM TEST", Colors.CYAN)))
    print("=" * 70 + "\n")
    
    # Система погоды
    weather_system = WeatherSystem()
    
    print(f"{Colors.GREEN}✓ WeatherSystem создана{Colors.RESET}")
    print(f"  Сезон: {weather_system.season.name_ru}\n")
    
    # Установка погоды
    print(f"{Colors.YELLOW}Установка погоды:{Colors.RESET}\n")
    
    weather_system.set_weather(WeatherType.SUNNY, duration=7200)
    print(f"  Установлено: {WeatherType.SUNNY.name_ru}")
    
    weather_system.set_weather(WeatherType.RAIN, region_id='starter_zone', duration=3600)
    print(f"  В регионе starter_zone: {WeatherType.RAIN.name_ru}")
    
    # Вывод погоды
    print(f"\n{Colors.YELLOW}Текущая погода:{Colors.RESET}")
    weather_system.print_weather()
    
    # Создание игрока
    player = Unit("Тест", UnitType.HERO, level=10)
    player.current_stats.fire_resist = 0.0
    
    # Применение эффектов
    print(f"{Colors.YELLOW}Применение эффектов:{Colors.RESET}\n")
    print(f"  До: fire_resist = {player.current_stats.fire_resist}")
    weather_system.apply_weather_effects(player, 'starter_zone')
    print(f"  После: fire_resist = {player.current_stats.fire_resist}")
    
    # Статистика
    print(f"\n{Colors.YELLOW}Статистика:{Colors.RESET}")
    stats = weather_system.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print(f"\n{Colors.GREEN}✓ WEATHER TEST COMPLETE!{Colors.RESET}\n")