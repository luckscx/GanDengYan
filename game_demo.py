#!/usr/bin/env python3
"""
干瞪眼游戏完整演示程序
展示游戏流程控制功能
"""

import time
import random
from src.game.game_engine import GameEngine
from src.game.turn_manager import TurnManager, TurnResult
from src.game.win_condition import WinConditionChecker, GameResult
from src.game.persistence import GamePersistence
from src.strategy.first_play import *
from src.strategy.follow_play import *


def main():
    """主函数"""
    print("=== 干瞪眼游戏完整演示 ===\n")
    
    # 设置随机种子
    random_seed = random.randint(0, 1000000)
    print(f"随机种子: {random_seed}")
    random.seed(random_seed)
    
    # 创建游戏引擎
    engine = GameEngine()
    
    # 设置回调函数
    engine.on_game_start = on_game_start
    engine.on_turn_start = on_turn_start
    engine.on_card_played = on_card_played
    engine.on_game_end = on_game_end
    engine.on_error = on_error
    
    # 添加玩家
    player_cnt = 2
    for i in range(player_cnt):
        player_name = f"玩家{i+1}"
        player = engine.add_player(player_name)
        engine.set_player_strategies(player, MoreCardFirstPlayStrategy(), Always2Follow())
    
    print(f"添加了 {player_cnt} 个玩家")
    
    # 开始游戏
    print("\n开始游戏...")
    start_time = time.time()
    
    # 运行游戏
    winner = engine.run_game()
    
    end_time = time.time()
    game_duration = end_time - start_time
    
    # 显示游戏结果
    print(f"\n=== 游戏结果 ===")
    if winner:
        print(f"获胜者: {winner.name}")
        print(f"游戏时长: {game_duration:.2f}秒")
        print(f"总轮次: {engine.game_state.round_number}")
    else:
        print("游戏异常结束")
    
    # 显示游戏统计
    show_game_statistics(engine.game_state)
    
    print("\n=== 演示完成 ===")


def on_game_start(game_state):
    """游戏开始回调"""
    print(f"\n🎮 游戏开始！")
    print(f"当前玩家: {game_state.get_current_player().name}")
    
    # 显示发牌结果
    print("\n发牌结果:")
    for player in game_state.players:
        dealer_mark = " (庄家)" if player.is_dealer else ""
        print(f"  {player.name}{dealer_mark}: {len(player.hand)}张牌  {player.hand}")


def on_turn_start(player, game_state):
    """回合开始回调"""
    print(f"\n--- 第{game_state.round_number}轮 ---")
    print(f"当前玩家: {player.name} (手牌: {len(player.hand)}张)")


def on_card_played(player, combo, game_state):
    """出牌回调"""
    print(f"  {player.name} 出牌: {combo}")
    
    # 检查是否获胜
    if not player.has_cards():
        print(f"🎉 {player.name} 获胜！")


def on_game_end(winner, game_state):
    """游戏结束回调"""
    if winner:
        print(f"\n🏆 游戏结束！获胜者: {winner.name}")
    else:
        print(f"\n游戏结束！无人获胜")


def on_error(error):
    """错误回调"""
    print(f"❌ 游戏错误: {error}")


def show_game_statistics(game_state):
    """显示游戏统计信息"""
    print(f"\n=== 游戏统计 ===")
    
    # 基本统计
    print(f"总轮次: {game_state.round_number}")
    print(f"剩余牌数: {len(game_state.deck)}")
    print(f"弃牌堆: {len(game_state.discard_pile)}张牌")
    
    # 玩家统计
    print(f"\n玩家统计:")
    for player in game_state.players:
        play_count = sum(1 for h in game_state.history 
                        if h.player_id == player.player_id and h.action.value == "出牌")
        pass_count = sum(1 for h in game_state.history 
                        if h.player_id == player.player_id and h.action.value == "不出")
        draw_count = sum(1 for h in game_state.history 
                        if h.player_id == player.player_id and h.action.value == "抽牌")
        
        print(f"  {player.name}:")
        print(f"    剩余手牌: {len(player.hand)}张")
        print(f"    出牌次数: {play_count}")
        print(f"    跳过次数: {pass_count}")
        print(f"    抽牌次数: {draw_count}")
    
if __name__ == "__main__":
    # 运行主演示
    main()
