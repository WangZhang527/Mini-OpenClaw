"""
Roguelike Dungeon Explorer - 游戏配置
可以在这里调整游戏参数
"""

# 窗口设置
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60

# 地图设置
MAP_WIDTH = 30
MAP_HEIGHT = 20
TILE_SIZE = 32

# 玩家设置
PLAYER_START_HP = 100
PLAYER_START_ATTACK = 10
PLAYER_START_DEFENSE = 5
PLAYER_START_POTIONS = 3

# 敌人设置（可调整难度）
ENEMY_TYPES = {
    'goblin': {
        'hp': 20,
        'attack': 5,
        'speed': 1,
        'xp': 10
    },
    'skeleton': {
        'hp': 30,
        'attack': 8,
        'speed': 1,
        'xp': 15
    },
    'orc': {
        'hp': 40,
        'attack': 10,
        'speed': 2,
        'xp': 25
    },
    'demon': {
        'hp': 60,
        'attack': 15,
        'speed': 2,
        'xp': 40
    },
    'dragon': {
        'hp': 100,
        'attack': 25,
        'speed': 3,
        'xp': 100
    }
}

# 物品设置
POTION_HEAL_AMOUNT = 30
WEAPON_ATTACK_BONUS = 5
SHIELD_DEFENSE_BONUS = 3

# 地牢设置
MAX_FLOOR = 10
BASE_ENEMY_COUNT = 3
ENEMY_PER_FLOOR = 2

# 难度倍率（每层敌人属性增长）
DIFFICULTY_MULTIPLIER = 0.2
