"""
游戏仿真主程序 - 运行1万次随机游戏并统计结果
"""

import sys
import os
from pathlib import Path

# 添加src目录到Python路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from simulation.game_simulator import GameSimulator


def main():
    """主函数"""
    print("干瞪眼游戏仿真程序")
    print("=" * 50)
    
    player_cnt = 6
    print(f"创建仿真器，玩家数量: {player_cnt}")

    # 创建仿真器
    simulator = GameSimulator(num_players=player_cnt)
    
    # 运行1万次游戏仿真
    num_games = 5000
    
    # 运行仿真
    stats = simulator.run_simulation(num_games, show_progress=True)
    
    # 打印统计结果
    simulator.print_statistics()
    
    # 导出详细结果到CSV文件
    # csv_filename = "simulation_results.csv"
    # simulator.export_results_to_csv(csv_filename)
    
    # print(f"\n仿真完成！详细结果已保存到: {csv_filename}")
    
    # 显示一些有趣的统计
    print("\n" + "="*60)
    print("关键发现:")
    print("="*60)
    
    if stats.completed_games > 0:
        print(f"1. 庄家胜率: {stats.dealer_win_rate*100:.2f}%")
        print(f"2. 非庄家胜率: {stats.non_dealer_win_rate*100:.2f}%")
        print(f"3. 理论平均胜率: {stats.theoretical_win_rate:.2f}% (100% ÷ {simulator.num_players}人)")
        print(f"4. 庄家优势: {stats.dealer_advantage:+.2f}%")
        
        if abs(stats.dealer_advantage) < 1.0:
            print("   → 庄家优势不明显，游戏相对平衡")
        elif stats.dealer_advantage > 0:
            print(f"   → 庄家具有明显优势 (+{stats.dealer_advantage:.2f}%)")
        else:
            print(f"   → 庄家处于劣势 ({stats.dealer_advantage:.2f}%)")
    
    print(f"5. 平均剩余牌数: {stats.average_remaining_cards:.2f}张")
    
    # 找出最常见的剩余牌数
    if stats.remaining_cards_distribution:
        most_common_remaining = max(
            stats.remaining_cards_distribution.items(),
            key=lambda x: x[1]
        )
        print(f"6. 最常见的剩余牌数: {most_common_remaining[0]}张 "
              f"({most_common_remaining[1]}局, "
              f"{most_common_remaining[1]/stats.total_games*100:.2f}%)")
    
    # 找出最常见的游戏轮数
    if stats.total_rounds_distribution:
        most_common_rounds = max(
            stats.total_rounds_distribution.items(),
            key=lambda x: x[1]
        )
        print(f"7. 最常见的游戏轮数: {most_common_rounds[0]}轮 "
              f"({most_common_rounds[1]}局, "
              f"{most_common_rounds[1]/stats.total_games*100:.2f}%)")
    
    print(f"8. 游戏完成率: {stats.completed_games/stats.total_games*100:.2f}%")
    
    if stats.game_duration_stats:
        print(f"9. 平均游戏时长: {stats.game_duration_stats['avg']:.4f}秒")


if __name__ == "__main__":
    main()
