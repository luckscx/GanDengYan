"""
游戏仿真主程序 - 运行1万次随机游戏并统计结果
"""

import csv
import sys
from pathlib import Path

# 添加src目录到Python路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from simulation.game_simulator import GameSimulator


def main():
    """主函数"""
    print("干瞪眼游戏仿真程序")
    print("=" * 50)
    

    results = []
    for player_cnt in range(2, 8):
        print(f"创建仿真器，玩家数量: {player_cnt}")

        # 创建仿真器
        simulator = GameSimulator(num_players=player_cnt)
        
        # 运行1万次游戏仿真
        num_games = 2000
        
        # 运行仿真
        stats = simulator.run_simulation(num_games, show_progress=False)
        
        print(f"玩家数量: {player_cnt} 庄家胜率 {stats.dealer_win_rate*100:.2f}% 理论平均胜率 {stats.theoretical_win_rate:.2f}% 庄家优势 {stats.dealer_advantage:+.2f}%")
            
        if abs(stats.dealer_advantage) < 1.0:
            print("   → 庄家优势不明显，游戏相对平衡")
        elif stats.dealer_advantage > 0:
            print(f"   → 庄家具有明显优势 (+{stats.dealer_advantage:.2f}%)")
        else:
            print(f"   → 庄家处于劣势 ({stats.dealer_advantage:.2f}%)")
        
        print(f"平均剩余牌数: {stats.average_remaining_cards:.2f}张")
        print(f"游戏完成率: {stats.completed_games/stats.total_games*100:.2f}%")

        stats.player_cnt = player_cnt
        results.append(stats)

    # 将结果保存到csv文件
    with open('simulation_results.csv', 'w') as f:
        writer = csv.writer(f)
        writer.writerow(['player_cnt', 'dealer_win_rate', 'theoretical_win_rate', 'dealer_advantage', 'average_remaining_cards', 'completed_games', 'total_games'])
        for result in results:
            writer.writerow([result.player_cnt, result.dealer_win_rate, result.theoretical_win_rate, result.dealer_advantage, result.average_remaining_cards, result.completed_games, result.total_games])

if __name__ == "__main__":
    main()
