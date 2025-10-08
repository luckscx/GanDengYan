#!/usr/bin/env python3
"""
干瞪眼游戏演示程序
"""

from src.game.game_state import GameState
from src.game.card import Card, Rank, Suit
from src.game.card_analyzer import CardAnalyzer
import random

# 获得当前的随机种子数值
random_seed = random.randint(0, 1000000)
print(f"当前随机种子: {random_seed}")
random.seed(random_seed)


def main():
    """主函数"""
    print("=== 干瞪眼游戏演示 ===\n")
    
    # 创建游戏状态
    game_state = GameState()
    
    # 添加玩家
    player1 = game_state.add_player("玩家1")
    player2 = game_state.add_player("玩家2")
    player3 = game_state.add_player("玩家3")
    
    print(f"添加了 {len(game_state.players)} 个玩家")
    
    # 开始游戏
    game_state.start_game()
    print(f"游戏开始！当前阶段: {game_state.phase.value}")
    
    # 显示发牌结果
    print("\n发牌结果:")
    for player in game_state.players:
        dealer_mark = " (庄家)" if player.is_dealer else ""
        print(f"{player.name}{dealer_mark}: {len(player.hand)}张牌")
        # 显示手牌
        hand_str = " ".join(str(card) for card in player.hand)
        print(f"  手牌: {hand_str}")
    
    # 显示当前玩家
    current_player = game_state.get_current_player()
    print(f"\n当前玩家: {current_player.name}")
    
    # 分析手牌
    analyzer = CardAnalyzer()
    print(f"\n{current_player.name} 的手牌分析:")
    combinations = analyzer.analyze_hand(current_player.hand)
    
    show_size = 10
    for i, combo in enumerate(combinations[:show_size]):  # 只显示前几个组合
        print(f"  {i+1}. {combo}")
    
    if len(combinations) > show_size:
        print(f"  ... 还有 {len(combinations) - show_size} 个组合")
    
    # 显示游戏摘要
    print(f"\n游戏摘要:")
    summary = game_state.get_game_summary()
    print(f"  阶段: {summary['phase']}")
    print(f"  轮次: {summary['round_number']}")
    print(f"  当前玩家: {summary['current_player']}")
    print(f"  剩余牌数: {summary['deck_size']}")
    
    print("\n=== 演示完成 ===")


if __name__ == "__main__":
    main()
