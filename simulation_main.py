"""
游戏仿真主程序 - 运行1万次随机游戏并统计结果
"""

from pathlib import Path

from src.simulation.game_simulator import GameSimulator


def main():
    """主函数"""
    print("干瞪眼游戏仿真程序")
    print("=" * 50)
    
    player_cnt = 6
    print(f"创建仿真器，玩家数量: {player_cnt}")

    # 创建仿真器
    simulator = GameSimulator(num_players=player_cnt)
    
    # 运行1万次游戏仿真
    num_games = 20000
    
    # 运行仿真
    stats = simulator.run_simulation(num_games, show_progress=True, use_multiprocessing=True, num_processes=16)
    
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
        print(f"庄家(首次出牌者)胜率: {stats.dealer_win_rate*100:.2f}%")
        print(f"理论平均胜率: {stats.theoretical_win_rate:.2f}% (100% ÷ {simulator.num_players}人)")
        print(f"庄家优势: {stats.dealer_advantage:+.2f}%")
        
        if abs(stats.dealer_advantage) < 1.0:
            print("   → 庄家优势不明显，游戏相对平衡")
        elif stats.dealer_advantage > 0:
            print(f"   → 庄家具有明显优势 (+{stats.dealer_advantage:.2f}%)")
        else:
            print(f"   → 庄家处于劣势 ({stats.dealer_advantage:.2f}%)")
    
    print(f"牌堆平均剩余牌数: {stats.average_remaining_cards:.2f}张")
    print(f"平均回合数: {stats.average_turn_number:.2f}回合")
    
    for strategy_name, count in stats.winner_first_play_strategy_distribution.items():
        percentage = count / stats.completed_games * 100
        print(f"胜利者首次出牌策略分布: {strategy_name}: {count}局 ({percentage:.2f}%)")
    
    for strategy_name, count in stats.winner_follow_play_strategy_distribution.items():
        percentage = count / stats.completed_games * 100
        print(f"胜利者接牌策略分布: {strategy_name}: {count}局 ({percentage:.2f}%)")
    
    print(f"游戏完成率: {stats.completed_games/stats.total_games*100:.2f}%")
    

if __name__ == "__main__":
    main()
