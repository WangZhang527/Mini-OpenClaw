"""
增强版 Minecraft 克隆 - 使用 Ursina 引擎
功能：3D 世界、方块放置/破坏、物品栏系统、无限地形生成、破坏进度圈
"""

from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random
import math

# 初始化应用
app = Ursina(title='Minecraft Clone', borderless=False, fullscreen=False, 
             window_size=(1280, 720), vsync=True)

# 方块类型定义
BLOCK_TYPES = {
    1: {'name': 'Grass', 'color': Color(0.3, 0.8, 0.2, 1)},
    2: {'name': 'Dirt', 'color': Color(0.55, 0.35, 0.17, 1)},
    3: {'name': 'Stone', 'color': Color(0.5, 0.5, 0.5, 1)},
    4: {'name': 'Wood', 'color': Color(0.55, 0.27, 0.07, 1)},
    5: {'name': 'Leaves', 'color': Color(0.2, 0.7, 0.2, 1)},
    6: {'name': 'Sand', 'color': Color(0.9, 0.85, 0.6, 1)},
    7: {'name': 'Water', 'color': Color(0.2, 0.4, 0.8, 0.7)},
}

# 全局变量
selected_block = 2  # 默认选中泥土
block_positions = {}  # 存储所有方块位置用于无限地形
chunk_size = 16  # 区块大小

# 简单的噪声函数（替代 noise 库）
def simple_noise(x, z, scale=0.1):
    """简单的伪随机噪声函数"""
    import math
    x = x * scale
    z = z * scale
    # 使用三角函数组合创建平滑噪声
    value = (math.sin(x) * math.cos(z) + 
             math.sin(x * 2.3) * math.cos(z * 1.7) * 0.5 +
             math.sin(x * 0.5) * math.cos(z * 0.5) * 0.25)
    return value

# 方块类
class Voxel(Button):
    def __init__(self, position=(0,0,0), block_type=2):
        super().__init__(
            parent=scene,
            position=position,
            model='cube',
            origin_y=0.5,
            texture='white_cube',
            color=BLOCK_TYPES[block_type]['color'],
            highlight_color=Color(1, 1, 0, 1),  # 黄色高亮
        )
        self.block_type = block_type
        self.position_key = (int(position[0]), int(position[1]), int(position[2]))
        block_positions[self.position_key] = self
    
    def input(self, key):
        if self.hovered:
            # 左键破坏方块（带进度圈）
            if key == 'left mouse down':
                destroy_block_with_animation(self)
            
            # 右键放置方块
            if key == 'right mouse down':
                place_block(self.position + mouse.normal)

# 破坏进度圈
class BreakProgress(Entity):
    def __init__(self):
        super().__init__(
            parent=camera.ui,
            model='quad',
            color=Color(0, 0, 0, 0.5),
            scale=(0.08, 0.08),
            position=(0, 0),
            visible=False
        )
        self.progress = 0
        self.target_block = None
        self.break_time = 0.5  # 破坏所需时间（秒）
        self.elapsed_time = 0
        
        # 创建进度圈（使用多个线段模拟圆环）
        self.ring_segments = []
        for i in range(10):
            segment = Entity(
                parent=self,
                model='quad',
                color=Color(1, 1, 1, 1),
                scale=(0.02, 0.02),
                visible=False
            )
            self.ring_segments.append(segment)
    
    def update(self):
        if self.visible and self.target_block:
            self.elapsed_time += time.dt
            self.progress = self.elapsed_time / self.break_time
            
            # 更新进度圈显示
            self.update_ring_display()
            
            # 完成破坏
            if self.progress >= 1.0:
                if self.target_block and self.target_block in scene.children:
                    destroy(self.target_block)
                self.reset()
    
    def update_ring_display(self):
        # 根据进度显示不同数量的线段
        active_segments = int(self.progress * len(self.ring_segments))
        for i, segment in enumerate(self.ring_segments):
            if i < active_segments:
                segment.visible = True
                # 计算线段位置（圆形排列）
                angle = (i / len(self.ring_segments)) * 2 * math.pi
                segment.position = (math.cos(angle) * 0.04, math.sin(angle) * 0.04, 0)
                segment.rotation = (0, 0, math.degrees(angle))
            else:
                segment.visible = False
    
    def start_breaking(self, target_block):
        self.target_block = target_block
        self.elapsed_time = 0
        self.progress = 0
        self.visible = True
    
    def reset(self):
        self.visible = False
        self.target_block = None
        self.elapsed_time = 0
        self.progress = 0

# 物品栏 UI
class Inventory(Entity):
    def __init__(self):
        super().__init__(parent=camera.ui)
        self.slots = []
        self.selected_index = 1  # 当前选中的方块类型（1-7）
        
        # 创建物品栏槽位
        for i in range(1, 8):
            slot = Entity(
                parent=self,
                model='quad',
                color=Color(0.3, 0.3, 0.3, 0.8),
                scale=(0.06, 0.06),
                position=(-0.3 + (i-1) * 0.1, -0.4, 0)
            )
            
            # 方块预览
            preview = Entity(
                parent=slot,
                model='cube',
                color=BLOCK_TYPES[i]['color'],
                scale=(0.5, 0.5, 0.5),
                rotation=(20, -20, 0)
            )
            
            # 数字标签
            number = Text(
                text=str(i),
                parent=slot,
                position=(-0.02, -0.02),
                scale=1.5,
                color=color.white
            )
            
            self.slots.append({'entity': slot, 'block_type': i, 'preview': preview})
        
        self.update_selection()
    
    def update_selection(self):
        for i, slot in enumerate(self.slots):
            if i + 1 == self.selected_index:
                slot['entity'].color = Color(0.8, 0.8, 0.2, 0.9)  # 选中高亮
                slot['entity'].scale = (0.07, 0.07)
            else:
                slot['entity'].color = Color(0.3, 0.3, 0.3, 0.8)
                slot['entity'].scale = (0.06, 0.06)
    
    def select_block(self, index):
        if 1 <= index <= 7:
            self.selected_index = index
            self.update_selection()
            return index

# 无限地形生成
def get_terrain_height(x, z):
    """使用简单噪声生成地形高度"""
    base_height = simple_noise(x, z, 0.05) * 4
    detail = simple_noise(x, z, 0.2) * 1
    return int(base_height + detail)

def generate_chunk(chunk_x, chunk_z):
    """生成一个区块的地形"""
    for x in range(chunk_size):
        for z in range(chunk_size):
            world_x = chunk_x * chunk_size + x
            world_z = chunk_z * chunk_size + z
            
            # 获取地形高度
            height = get_terrain_height(world_x, world_z)
            
            # 生成方块
            for y in range(height, -3, -1):
                pos_key = (world_x, y, world_z)
                if pos_key not in block_positions:
                    if y == height:
                        # 地表：草地或沙子（靠近水）
                        if height < -1:
                            block_type = 6  # 沙子
                        else:
                            block_type = 1  # 草地
                    elif y > height - 3:
                        block_type = 2  # 泥土
                    else:
                        block_type = 3  # 石头
                    
                    Voxel(position=(world_x, y, world_z), block_type=block_type)
            
            # 随机生成树木（只在草地上）
            if random.random() < 0.02 and height > -1:
                generate_tree(world_x, height + 1, world_z)

def generate_tree(x, y, z):
    """生成一棵树"""
    # 树干
    for i in range(4):
        pos_key = (x, y + i, z)
        if pos_key not in block_positions:
            Voxel(position=(x, y + i, z), block_type=4)
    
    # 树叶
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            for dy in range(3, 6):
                if abs(dx) + abs(dz) + abs(dy - 4) < 4:
                    pos_key = (x + dx, y + dy, z + dz)
                    if pos_key not in block_positions:
                        Voxel(position=(x + dx, y + dy, z + dz), block_type=5)

# 放置方块
def place_block(position):
    pos_key = (int(position[0]), int(position[1]), int(position[2]))
    if pos_key not in block_positions:
        Voxel(position=position, block_type=selected_block)

# 带进度圈的方块破坏
break_progress = BreakProgress()

def destroy_block_with_animation(voxel):
    break_progress.start_breaking(voxel)

# 天空
class Sky(Entity):
    def __init__(self):
        super().__init__(
            parent=scene,
            model='sphere',
            texture='sky_sunset',
            scale=150,
            double_sided=True
        )

# 玩家控制器
player = FirstPersonController(speed=8)
player.cursor.visible = True
player.gravity = 0.5
player.y = 10  # 从高处开始，避免卡在地形里

# 相机设置
camera.fov = 90

# 创建天空
sky = Sky()

# 创建物品栏
inventory = Inventory()

# 手部模型
class Hand(Entity):
    def __init__(self):
        super().__init__(
            parent=camera.ui,
            model='cube',
            texture='white_cube',
            scale=(0.2, 0.4),
            rotation=(-30, -40, 0),
            position=(0.5, -0.6),
            color=Color(1, 0.78, 0.59, 1)
        )
    
    def active(self):
        self.position = (0.4, -0.5)
    
    def passive(self):
        self.position = (0.5, -0.6)

hand = Hand()

# 初始地形生成（玩家周围）
print("Generating initial terrain...")
for cx in range(-2, 3):
    for cz in range(-2, 3):
        generate_chunk(cx, cz)
print("Initial terrain generated!")

# 操作提示
help_text = """
Controls:
WASD - Move
Space - Jump
Left Click (hold) - Break block (with progress circle)
Right Click - Place selected block
1-7 - Select block type
Mouse - Look around
ESC - Release mouse
"""

text = Text(
    text=help_text,
    position=(-0.85, 0.45),
    scale=0.7,
    color=color.white,
    background=True,
    background_color=Color(0, 0, 0, 0.6)
)

# 当前选中方块显示
selected_block_text = Text(
    text='Selected: Dirt',
    position=(-0.85, 0.35),
    scale=0.7,
    color=color.yellow,
    background=True,
    background_color=Color(0, 0, 0, 0.6)
)

# 坐标显示
coord_text = Text(
    text='',
    position=(-0.85, 0.3),
    scale=0.6,
    color=color.white,
    background=True,
    background_color=Color(0, 0, 0, 0.6)
)

# 动态地形生成
last_player_chunk = (None, None)

def update():
    global selected_block, last_player_chunk
    
    # 手的动画
    if held_keys['left mouse'] or held_keys['right mouse']:
        hand.active()
    else:
        hand.passive()
    
    # 更新选中方块显示
    selected_block_text.text = f'Selected: {BLOCK_TYPES[selected_block]["name"]}'
    
    # 更新坐标显示
    coord_text.text = f'Pos: {int(player.x)}, {int(player.y)}, {int(player.z)}'
    
    # 动态生成周围地形
    player_chunk_x = int(player.x // chunk_size)
    player_chunk_z = int(player.z // chunk_size)
    
    if (player_chunk_x, player_chunk_z) != last_player_chunk:
        # 生成玩家周围的区块
        for cx in range(player_chunk_x - 2, player_chunk_x + 3):
            for cz in range(player_chunk_z - 2, player_chunk_z + 3):
                generate_chunk(cx, cz)
        last_player_chunk = (player_chunk_x, player_chunk_z)

# 键盘输入处理
def input(key):
    global selected_block
    
    # 数字键选择方块
    if key in ['1', '2', '3', '4', '5', '6', '7']:
        selected_block = inventory.select_block(int(key))
    
    # 左键松开时重置进度圈
    if key == 'left mouse up':
        break_progress.reset()

# 运行游戏
print("=" * 50)
print("Enhanced Minecraft Clone Started!")
print("=" * 50)
print("Features:")
print("  ✓ Break progress circle")
print("  ✓ Inventory system (keys 1-7)")
print("  ✓ Infinite terrain generation")
print("=" * 50)
print("Controls:")
print("  WASD - Move")
print("  Space - Jump")
print("  Left Click (hold) - Break block")
print("  Right Click - Place selected block")
print("  1-7 - Select block type")
print("  Mouse - Look around")
print("=" * 50)
print("Game window opened. Enjoy!")
print("=" * 50)

app.run()
