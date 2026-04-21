"""
游戏初始化测试
"""

import sys
import os

# 添加游戏目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    # 测试导入
    print("测试导入模块...")
    import pygame
    pygame.init()
    print("✅ Pygame 导入成功")
    
    # 测试游戏类初始化（不启动窗口）
    print("\n测试游戏类...")
    from game import DungeonGenerator, Player, Enemy, Item, TileType
    
    # 测试地牢生成
    print("测试地牢生成...")
    dungeon = DungeonGenerator(30, 20)
    tiles = dungeon.generate(floor_level=1)
    print(f"✅ 地牢生成成功: {len(dungeon.rooms)} 个房间")
    
    # 测试玩家
    print("\n测试玩家...")
    player = Player(5, 5)
    print(f"✅ 玩家创建成功: HP={player.hp}, ATK={player.attack}, DEF={player.defense}")
    
    # 测试敌人
    print("\n测试敌人...")
    enemy_types = ['goblin', 'skeleton', 'orc', 'demon', 'dragon']
    for etype in enemy_types:
        e = Enemy(10, 10, etype, floor_level=1)
        print(f"  ✅ {etype.capitalize()}: HP={e.max_hp}, ATK={e.attack}")
    
    # 测试物品
    print("\n测试物品...")
    item_types = ['health_potion', 'gold', 'weapon', 'shield']
    for itype in item_types:
        i = Item(15, 15, itype)
        print(f"  ✅ {i.name}")
    
    print("\n" + "="*50)
    print("✅ 所有测试通过！游戏可以正常运行！")
    print("="*50)
    
except Exception as e:
    print(f"\n❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
