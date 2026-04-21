"""
Roguelike Dungeon Explorer
一个随机地牢探险游戏
"""

import pygame
import random
import math
from enum import Enum
from dataclasses import dataclass
from typing import List, Tuple, Optional

# 初始化
pygame.init()

# 常量
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
TILE_SIZE = 32
MAP_WIDTH = 30
MAP_HEIGHT = 20
FPS = 60

# 颜色
COLORS = {
    'black': (0, 0, 0),
    'white': (255, 255, 255),
    'gray': (100, 100, 100),
    'dark_gray': (50, 50, 50),
    'red': (220, 60, 60),
    'green': (60, 220, 60),
    'blue': (60, 60, 220),
    'yellow': (255, 220, 0),
    'orange': (255, 140, 0),
    'purple': (160, 60, 200),
    'cyan': (60, 200, 200),
    'brown': (139, 90, 43),
    'gold': (255, 215, 0),
    'dark_red': (139, 0, 0),
    'light_blue': (135, 206, 235),
}

# Tile类型
class TileType(Enum):
    WALL = 0
    FLOOR = 1
    STAIRS = 2

# 方向
class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

@dataclass
class Tile:
    type: TileType
    x: int
    y: int
    explored: bool = False
    
class DungeonGenerator:
    """地牢生成器"""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.tiles = [[Tile(TileType.WALL, x, y) for y in range(height)] for x in range(width)]
        self.rooms = []
    
    def generate(self, floor_level: int = 1) -> List[List[Tile]]:
        """生成地牢"""
        self.tiles = [[Tile(TileType.WALL, x, y) for y in range(self.height)] for x in range(self.width)]
        self.rooms = []
        
        # 生成房间数量随层数增加
        num_rooms = random.randint(5, 8) + floor_level // 2
        
        # 尝试放置房间
        for _ in range(num_rooms * 10):
            if len(self.rooms) >= num_rooms:
                break
            self._try_place_room()
        
        # 连接房间
        self._connect_rooms()
        
        # 放置楼梯
        if len(self.rooms) >= 2:
            last_room = self.rooms[-1]
            stair_x = last_room.centerx
            stair_y = last_room.centery
            self.tiles[stair_x][stair_y].type = TileType.STAIRS
        
        return self.tiles
    
    def _try_place_room(self):
        """尝试放置房间"""
        room_width = random.randint(4, 8)
        room_height = random.randint(4, 6)
        x = random.randint(1, self.width - room_width - 1)
        y = random.randint(1, self.height - room_height - 1)
        
        # 检查是否与其他房间重叠
        new_room = pygame.Rect(x, y, room_width, room_height)
        for room in self.rooms:
            if new_room.colliderect(room.inflate(2, 2)):
                return
        
        # 放置房间
        for rx in range(x, x + room_width):
            for ry in range(y, y + room_height):
                self.tiles[rx][ry].type = TileType.FLOOR
        
        self.rooms.append(new_room)
    
    def _connect_rooms(self):
        """连接所有房间"""
        for i in range(len(self.rooms) - 1):
            room1 = self.rooms[i]
            room2 = self.rooms[i + 1]
            
            # 创建走廊
            x1, y1 = room1.centerx, room1.centery
            x2, y2 = room2.centerx, room2.centery
            
            # 先水平再垂直
            if random.random() < 0.5:
                self._create_h_corridor(x1, x2, y1)
                self._create_v_corridor(y1, y2, x2)
            else:
                self._create_v_corridor(y1, y2, x1)
                self._create_h_corridor(x1, x2, y2)
    
    def _create_h_corridor(self, x1: int, x2: int, y: int):
        """创建水平走廊"""
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 < x < self.width and 0 < y < self.height:
                self.tiles[x][y].type = TileType.FLOOR
    
    def _create_v_corridor(self, y1: int, y2: int, x: int):
        """创建垂直走廊"""
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 < x < self.width and 0 < y < self.height:
                self.tiles[x][y].type = TileType.FLOOR
    
    def get_player_spawn(self) -> Tuple[int, int]:
        """获取玩家出生点"""
        if self.rooms:
            room = self.rooms[0]
            return room.centerx, room.centery
        return self.width // 2, self.height // 2

class Entity:
    """实体基类"""
    
    def __init__(self, x: int, y: int, char: str, color: Tuple[int, int, int], name: str):
        self.x = x
        self.y = y
        self.char = char
        self.color = color
        self.name = name
    
    def move(self, dx: int, dy: int, tiles: List[List[Tile]]) -> bool:
        """移动实体"""
        new_x = self.x + dx
        new_y = self.y + dy
        
        if 0 <= new_x < len(tiles) and 0 <= new_y < len(tiles[0]):
            if tiles[new_x][new_y].type != TileType.WALL:
                self.x = new_x
                self.y = new_y
                return True
        return False
    
    def draw(self, screen: pygame.Surface, camera_x: int, camera_y: int):
        """绘制实体"""
        font = pygame.font.Font(None, TILE_SIZE + 8)
        text = font.render(self.char, True, self.color)
        screen_x = (self.x - camera_x) * TILE_SIZE + TILE_SIZE // 4
        screen_y = (self.y - camera_y) * TILE_SIZE + TILE_SIZE // 4
        screen.blit(text, (screen_x, screen_y))

class Player(Entity):
    """玩家类"""
    
    def __init__(self, x: int, y: int):
        super().__init__(x, y, '@', COLORS['yellow'], 'Player')
        self.max_hp = 100
        self.hp = self.max_hp
        self.attack = 10
        self.defense = 5
        self.gold = 0
        self.kills = 0
        self.potions = 3
        self.weapon_level = 1
        self.invincible_timer = 0
    
    def heal(self, amount: int):
        """治疗"""
        self.hp = min(self.max_hp, self.hp + amount)
    
    def take_damage(self, amount: int) -> int:
        """受到伤害"""
        if self.invincible_timer > 0:
            return 0
        damage = max(1, amount - self.defense)
        self.hp -= damage
        self.invincible_timer = 30  # 无敌帧
        return damage
    
    def update(self):
        """更新状态"""
        if self.invincible_timer > 0:
            self.invincible_timer -= 1

class Enemy(Entity):
    """敌人类"""
    
    TYPES = {
        'goblin': {'char': 'G', 'color': 'green', 'hp': 20, 'attack': 5, 'speed': 1, 'xp': 10},
        'orc': {'char': 'O', 'color': 'dark_red', 'hp': 40, 'attack': 10, 'speed': 2, 'xp': 25},
        'skeleton': {'char': 'S', 'color': 'white', 'hp': 30, 'attack': 8, 'speed': 1, 'xp': 15},
        'demon': {'char': 'D', 'color': 'purple', 'hp': 60, 'attack': 15, 'speed': 2, 'xp': 40},
        'dragon': {'char': '龍', 'color': 'orange', 'hp': 100, 'attack': 25, 'speed': 3, 'xp': 100},
    }
    
    def __init__(self, x: int, y: int, enemy_type: str, floor_level: int = 1):
        data = self.TYPES.get(enemy_type, self.TYPES['goblin'])
        super().__init__(x, y, data['char'], COLORS[data['color']], enemy_type.capitalize())
        
        # 根据层数增强敌人
        multiplier = 1 + (floor_level - 1) * 0.2
        self.max_hp = int(data['hp'] * multiplier)
        self.hp = self.max_hp
        self.attack = int(data['attack'] * multiplier)
        self.speed = data['speed']
        self.xp_reward = int(data['xp'] * multiplier)
        self.move_counter = 0
    
    def update(self, player: Player, tiles: List[List[Tile]]):
        """AI行为"""
        self.move_counter += 1
        if self.move_counter < self.speed:
            return
        self.move_counter = 0
        
        # 简单追踪AI
        dx = 0
        dy = 0
        
        if abs(player.x - self.x) > abs(player.y - self.y):
            dx = 1 if player.x > self.x else -1
        else:
            dy = 1 if player.y > self.y else -1
        
        # 随机移动增加变化
        if random.random() < 0.3:
            dx = random.choice([-1, 0, 1])
            dy = random.choice([-1, 0, 1])
        
        self.move(dx, dy, tiles)

class Item(Entity):
    """物品类"""
    
    TYPES = {
        'health_potion': {'char': '!', 'color': 'red', 'name': 'Health Potion'},
        'gold': {'char': '$', 'color': 'gold', 'name': 'Gold'},
        'weapon': {'char': '/', 'color': 'cyan', 'name': 'Weapon Upgrade'},
        'shield': {'char': '[', 'color': 'blue', 'name': 'Shield'},
    }
    
    def __init__(self, x: int, y: int, item_type: str):
        data = self.TYPES.get(item_type, self.TYPES['gold'])
        super().__init__(x, y, data['char'], COLORS[data['color']], data['name'])
        self.item_type = item_type

class Game:
    """游戏主类"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Roguelike Dungeon Explorer - 罗伊斯的冒险")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # 游戏状态
        self.floor_level = 1
        self.game_state = 'playing'  # playing, dead, win
        
        # 初始化地牢
        self.dungeon_gen = DungeonGenerator(MAP_WIDTH, MAP_HEIGHT)
        self.tiles = self.dungeon_gen.generate(self.floor_level)
        
        # 创建玩家
        spawn_x, spawn_y = self.dungeon_gen.get_player_spawn()
        self.player = Player(spawn_x, spawn_y)
        
        # 敌人和物品列表
        self.enemies: List[Enemy] = []
        self.items: List[Item] = []
        self.particles: List[dict] = []
        
        # 生成敌人和物品
        self._spawn_entities()
        
        # 相机
        self.camera_x = 0
        self.camera_y = 0
        
        # 消息日志
        self.messages: List[Tuple[str, Tuple[int, int, int]]] = []
        self.add_message("欢迎来到地牢！找到楼梯进入下一层！", COLORS['yellow'])
    
    def _spawn_entities(self):
        """生成敌人和物品"""
        self.enemies.clear()
        self.items.clear()
        
        # 根据层数生成敌人
        num_enemies = 3 + self.floor_level * 2
        enemy_types = ['goblin', 'skeleton']
        
        if self.floor_level >= 3:
            enemy_types.append('orc')
        if self.floor_level >= 5:
            enemy_types.append('demon')
        if self.floor_level >= 7:
            enemy_types.append('dragon')
        
        for _ in range(num_enemies):
            x, y = self._get_random_floor_tile()
            if x and y:
                enemy_type = random.choice(enemy_types)
                self.enemies.append(Enemy(x, y, enemy_type, self.floor_level))
        
        # 生成物品
        num_items = random.randint(2, 5)
        item_types = ['health_potion', 'gold', 'gold', 'gold']
        
        if self.floor_level % 2 == 0:
            item_types.append('weapon')
        
        for _ in range(num_items):
            x, y = self._get_random_floor_tile()
            if x and y:
                item_type = random.choice(item_types)
                self.items.append(Item(x, y, item_type))
    
    def _get_random_floor_tile(self) -> Tuple[Optional[int], Optional[int]]:
        """获取随机地板位置"""
        attempts = 100
        while attempts > 0:
            x = random.randint(0, MAP_WIDTH - 1)
            y = random.randint(0, MAP_HEIGHT - 1)
            
            if self.tiles[x][y].type == TileType.FLOOR:
                # 检查是否与玩家重叠
                if (x, y) != (self.player.x, self.player.y):
                    # 检查是否与敌人重叠
                    if not any(e.x == x and e.y == y for e in self.enemies):
                        return x, y
            attempts -= 1
        return None, None
    
    def add_message(self, text: str, color: Tuple[int, int, int] = None):
        """添加消息"""
        if color is None:
            color = COLORS['white']
        self.messages.append((text, color))
        if len(self.messages) > 5:
            self.messages.pop(0)
    
    def add_particle(self, x: int, y: int, color: Tuple[int, int, int], text: str = ""):
        """添加粒子效果"""
        self.particles.append({
            'x': x,
            'y': y,
            'color': color,
            'text': text,
            'timer': 60,
            'vy': -1
        })
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if self.game_state == 'playing':
                    # 移动
                    dx, dy = 0, 0
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        dy = -1
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        dy = 1
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        dx = -1
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        dx = 1
                    elif event.key == pygame.K_SPACE:
                        # 攻击周围敌人
                        self._player_attack()
                    elif event.key == pygame.K_h:
                        # 使用血瓶
                        self._use_potion()
                    
                    if dx != 0 or dy != 0:
                        self._player_move(dx, dy)
                
                elif self.game_state in ['dead', 'win']:
                    if event.key == pygame.K_r:
                        self.__init__()  # 重新开始
    
    def _player_move(self, dx: int, dy: int):
        """玩家移动"""
        # 尝试移动
        if self.player.move(dx, dy, self.tiles):
            # 检查是否踩到物品
            self._check_item_pickup()
            
            # 检查是否踩到楼梯
            if self.tiles[self.player.x][self.player.y].type == TileType.STAIRS:
                self._next_floor()
            
            # 更新敌人
            self._update_enemies()
    
    def _player_attack(self):
        """玩家攻击"""
        attacked = False
        for enemy in self.enemies[:]:
            # 检查周围8格
            if abs(enemy.x - self.player.x) <= 1 and abs(enemy.y - self.player.y) <= 1:
                damage = self.player.attack + random.randint(-2, 2)
                enemy.hp -= damage
                self.add_particle(enemy.x, enemy.y, COLORS['red'], f"-{damage}")
                self.add_message(f"你攻击了 {enemy.name}，造成 {damage} 点伤害！", COLORS['yellow'])
                attacked = True
                
                if enemy.hp <= 0:
                    self.enemies.remove(enemy)
                    self.player.kills += 1
                    self.player.gold += enemy.xp_reward
                    self.add_message(f"你击败了 {enemy.name}！获得 {enemy.xp_reward} 金币", COLORS['gold'])
        
        if not attacked:
            self.add_message("周围没有敌人", COLORS['gray'])
        
        # 更新敌人
        self._update_enemies()
    
    def _use_potion(self):
        """使用血瓶"""
        if self.player.potions > 0:
            heal_amount = 30
            self.player.potions -= 1
            self.player.heal(heal_amount)
            self.add_message(f"使用血瓶，恢复 {heal_amount} HP！", COLORS['green'])
            self.add_particle(self.player.x, self.player.y, COLORS['green'], f"+{heal_amount}")
        else:
            self.add_message("没有血瓶了！", COLORS['red'])
    
    def _check_item_pickup(self):
        """检查拾取物品"""
        for item in self.items[:]:
            if item.x == self.player.x and item.y == self.player.y:
                if item.item_type == 'health_potion':
                    self.player.potions += 1
                    self.add_message("拾取了血瓶！", COLORS['green'])
                elif item.item_type == 'gold':
                    gold_amount = random.randint(5, 15) * self.floor_level
                    self.player.gold += gold_amount
                    self.add_message(f"拾取了 {gold_amount} 金币！", COLORS['gold'])
                elif item.item_type == 'weapon':
                    self.player.attack += 5
                    self.player.weapon_level += 1
                    self.add_message("武器升级！攻击力 +5！", COLORS['cyan'])
                elif item.item_type == 'shield':
                    self.player.defense += 3
                    self.add_message("拾取了盾牌！防御力 +3！", COLORS['blue'])
                
                self.items.remove(item)
    
    def _update_enemies(self):
        """更新敌人"""
        for enemy in self.enemies:
            enemy.update(self.player, self.tiles)
            
            # 检查是否与玩家碰撞
            if enemy.x == self.player.x and enemy.y == self.player.y:
                damage = enemy.attack
                actual_damage = self.player.take_damage(damage)
                if actual_damage > 0:
                    self.add_message(f"{enemy.name} 攻击了你，造成 {actual_damage} 点伤害！", COLORS['red'])
                    self.add_particle(self.player.x, self.player.y, COLORS['red'], f"-{actual_damage}")
        
        # 检查玩家死亡
        if self.player.hp <= 0:
            self.game_state = 'dead'
            self.add_message("你死了！按 R 重新开始", COLORS['red'])
    
    def _next_floor(self):
        """进入下一层"""
        self.floor_level += 1
        
        if self.floor_level > 10:
            self.game_state = 'win'
            self.add_message("恭喜！你通关了地牢！", COLORS['gold'])
            return
        
        # 生成新地牢
        self.tiles = self.dungeon_gen.generate(self.floor_level)
        spawn_x, spawn_y = self.dungeon_gen.get_player_spawn()
        self.player.x = spawn_x
        self.player.y = spawn_y
        
        # 生成新敌人和物品
        self._spawn_entities()
        
        self.add_message(f"进入第 {self.floor_level} 层！", COLORS['yellow'])
    
    def update(self):
        """更新游戏状态"""
        self.player.update()
        
        # 更新粒子
        for particle in self.particles[:]:
            particle['timer'] -= 1
            particle['y'] += particle['vy'] * 0.05
            if particle['timer'] <= 0:
                self.particles.remove(particle)
        
        # 更新相机
        self.camera_x = max(0, min(self.player.x - SCREEN_WIDTH // TILE_SIZE // 2, MAP_WIDTH - SCREEN_WIDTH // TILE_SIZE))
        self.camera_y = max(0, min(self.player.y - SCREEN_HEIGHT // TILE_SIZE // 2, MAP_HEIGHT - SCREEN_HEIGHT // TILE_SIZE))
    
    def draw(self):
        """绘制游戏"""
        self.screen.fill(COLORS['black'])
        
        # 绘制地图
        for x in range(max(0, self.camera_x), min(MAP_WIDTH, self.camera_x + SCREEN_WIDTH // TILE_SIZE + 1)):
            for y in range(max(0, self.camera_y), min(MAP_HEIGHT, self.camera_y + SCREEN_HEIGHT // TILE_SIZE + 1)):
                tile = self.tiles[x][y]
                screen_x = (x - self.camera_x) * TILE_SIZE
                screen_y = (y - self.camera_y) * TILE_SIZE
                
                if tile.type == TileType.WALL:
                    pygame.draw.rect(self.screen, COLORS['dark_gray'], (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                    pygame.draw.rect(self.screen, COLORS['gray'], (screen_x, screen_y, TILE_SIZE, TILE_SIZE), 1)
                elif tile.type == TileType.FLOOR:
                    pygame.draw.rect(self.screen, COLORS['dark_gray'], (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                elif tile.type == TileType.STAIRS:
                    pygame.draw.rect(self.screen, COLORS['dark_gray'], (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                    font = pygame.font.Font(None, TILE_SIZE + 8)
                    text = font.render('>', True, COLORS['yellow'])
                    self.screen.blit(text, (screen_x + TILE_SIZE // 4, screen_y + TILE_SIZE // 4))
        
        # 绘制物品
        for item in self.items:
            item.draw(self.screen, self.camera_x, self.camera_y)
        
        # 绘制敌人
        for enemy in self.enemies:
            enemy.draw(self.screen, self.camera_x, self.camera_y)
            # 绘制血条
            screen_x = (enemy.x - self.camera_x) * TILE_SIZE
            screen_y = (enemy.y - self.camera_y) * TILE_SIZE - 5
            hp_ratio = enemy.hp / enemy.max_hp
            pygame.draw.rect(self.screen, COLORS['red'], (screen_x, screen_y, TILE_SIZE, 3))
            pygame.draw.rect(self.screen, COLORS['green'], (screen_x, screen_y, int(TILE_SIZE * hp_ratio), 3))
        
        # 绘制玩家
        if self.player.invincible_timer == 0 or self.player.invincible_timer % 4 < 2:
            self.player.draw(self.screen, self.camera_x, self.camera_y)
        
        # 绘制粒子
        for particle in self.particles:
            screen_x = (particle['x'] - self.camera_x) * TILE_SIZE
            screen_y = (particle['y'] - self.camera_y) * TILE_SIZE + particle['timer'] * 0.5
            if particle['text']:
                font = pygame.font.Font(None, 24)
                text = font.render(particle['text'], True, particle['color'])
                self.screen.blit(text, (screen_x, screen_y))
        
        # 绘制UI
        self._draw_ui()
        
        pygame.display.flip()
    
    def _draw_ui(self):
        """绘制UI"""
        # 状态栏背景
        pygame.draw.rect(self.screen, COLORS['dark_gray'], (0, 0, SCREEN_WIDTH, 60))
        pygame.draw.line(self.screen, COLORS['gray'], (0, 60), (SCREEN_WIDTH, 60), 2)
        
        font = pygame.font.Font(None, 28)
        
        # HP条
        hp_text = font.render(f"HP: {self.player.hp}/{self.player.max_hp}", True, COLORS['white'])
        self.screen.blit(hp_text, (20, 10))
        pygame.draw.rect(self.screen, COLORS['dark_red'], (20, 35, 200, 15))
        hp_width = int(200 * self.player.hp / self.player.max_hp)
        pygame.draw.rect(self.screen, COLORS['red'], (20, 35, hp_width, 15))
        
        # 层数
        floor_text = font.render(f"Floor: {self.floor_level}/10", True, COLORS['yellow'])
        self.screen.blit(floor_text, (250, 10))
        
        # 击杀数
        kills_text = font.render(f"Kills: {self.player.kills}", True, COLORS['orange'])
        self.screen.blit(kills_text, (250, 35))
        
        # 金币
        gold_text = font.render(f"Gold: {self.player.gold}", True, COLORS['gold'])
        self.screen.blit(gold_text, (400, 10))
        
        # 血瓶
        potion_text = font.render(f"Potions: {self.player.potions} (H to use)", True, COLORS['green'])
        self.screen.blit(potion_text, (400, 35))
        
        # 攻击力
        atk_text = font.render(f"ATK: {self.player.attack}", True, COLORS['cyan'])
        self.screen.blit(atk_text, (600, 10))
        
        # 防御力
        def_text = font.render(f"DEF: {self.player.defense}", True, COLORS['blue'])
        self.screen.blit(def_text, (600, 35))
        
        # 消息日志
        y_offset = SCREEN_HEIGHT - 120
        for i, (msg, color) in enumerate(self.messages[-4:]):
            msg_text = font.render(msg, True, color)
            self.screen.blit(msg_text, (20, y_offset + i * 25))
        
        # 控制提示
        controls_font = pygame.font.Font(None, 22)
        controls = controls_font.render("WASD/Arrows: Move | Space: Attack | H: Use Potion", True, COLORS['gray'])
        self.screen.blit(controls, (SCREEN_WIDTH - 400, SCREEN_HEIGHT - 25))
        
        # 游戏结束画面
        if self.game_state == 'dead':
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill(COLORS['black'])
            overlay.set_alpha(180)
            self.screen.blit(overlay, (0, 0))
            
            big_font = pygame.font.Font(None, 72)
            death_text = big_font.render("YOU DIED", True, COLORS['red'])
            self.screen.blit(death_text, (SCREEN_WIDTH // 2 - death_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
            
            stats_font = pygame.font.Font(None, 36)
            stats = stats_font.render(f"Floor: {self.floor_level} | Kills: {self.player.kills} | Gold: {self.player.gold}", True, COLORS['white'])
            self.screen.blit(stats, (SCREEN_WIDTH // 2 - stats.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
            
            restart = stats_font.render("Press R to Restart", True, COLORS['yellow'])
            self.screen.blit(restart, (SCREEN_WIDTH // 2 - restart.get_width() // 2, SCREEN_HEIGHT // 2 + 60))
        
        elif self.game_state == 'win':
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill(COLORS['black'])
            overlay.set_alpha(180)
            self.screen.blit(overlay, (0, 0))
            
            big_font = pygame.font.Font(None, 72)
            win_text = big_font.render("VICTORY!", True, COLORS['gold'])
            self.screen.blit(win_text, (SCREEN_WIDTH // 2 - win_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
            
            stats_font = pygame.font.Font(None, 36)
            stats = stats_font.render(f"Total Kills: {self.player.kills} | Total Gold: {self.player.gold}", True, COLORS['white'])
            self.screen.blit(stats, (SCREEN_WIDTH // 2 - stats.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
            
            restart = stats_font.render("Press R to Play Again", True, COLORS['yellow'])
            self.screen.blit(restart, (SCREEN_WIDTH // 2 - restart.get_width() // 2, SCREEN_HEIGHT // 2 + 60))
    
    def run(self):
        """游戏主循环"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
