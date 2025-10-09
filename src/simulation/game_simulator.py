"""
游戏仿真器 - 用于运行大量随机游戏并收集统计数据
"""

from __future__ import annotations

import random
import time
import multiprocessing as mp
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict, Counter

from ..game.game_engine import GameEngine
from ..game.game_state import GameState, Player
from ..strategy.first_play import * 
from ..strategy.follow_play import *


@dataclass
class GameResult:
    """单局游戏结果"""
    game_id: int
    winner: Optional[Player]
    winner_is_dealer: bool
    total_action_turns: int
    remaining_cards: int
    total_rounds: int
    game_duration: float
    players_card_counts: List[int] = field(default_factory=list)
    dealer_id: int = -1
    winner_first_play_strategy: Optional[str] = None
    winner_follow_play_strategy: Optional[str] = None


@dataclass
class SimulationStats:
    """仿真统计数据"""
    total_games: int = 0
    completed_games: int = 0
    dealer_wins: int = 0
    non_dealer_wins: int = 0
    no_winner_games: int = 0
    remaining_cards_distribution: Dict[int, int] = field(default_factory=dict)
    total_rounds_distribution: Dict[int, int] = field(default_factory=dict)
    game_duration_stats: Dict[str, float] = field(default_factory=dict)
    winner_name_distribution: Dict[str, int] = field(default_factory=dict)
    winner_first_play_strategy_distribution: Dict[str, int] = field(default_factory=dict)
    winner_follow_play_strategy_distribution: Dict[str, int] = field(default_factory=dict)
    average_remaining_cards: float = 0.0
    average_turn_number: float = 0.0
    dealer_win_rate: float = 0.0
    non_dealer_win_rate: float = 0.0
    theoretical_win_rate: float = 0.0  # 理论平均胜率 (100% / 玩家数量)
    dealer_advantage: float = 0.0  # 庄家优势 (实际胜率 - 理论胜率)


class RandomStrategy(BaseStrategy):
    """随机策略 - 用于仿真测试"""
    
    def select_best_play(self, game_state: GameState, player: Player, 
                        playable_combinations: List) -> Optional:
        """随机选择出牌组合"""
        if not playable_combinations:
            return None
        
        # 随机选择，但有一定概率不出牌
        if random.random() < 0.1:  # 10%概率不出牌
            return None
        
        return random.choice(playable_combinations)


def _run_single_game_worker(args):
    """
    单局游戏工作函数 - 用于多进程并行处理
    """
    game_id, num_players = args
    
    start_time = time.time()
    
    # 创建游戏引擎
    engine = GameEngine()
    
    # 添加玩家
    first_play_strategy_list = [RandomFirstPlay(), SmallFirstPlay(), MoreCardFirstPlayStrategy(), BiggestCardFirstPlayStrategy(), CustomFirstPlayStrategy()]
    follow_play_strategy_list = [RandomFollow(), Always2Follow(), BombFollow()]
    players = []
    for i in range(num_players):
        player = engine.add_player(f"P_{i + 1}")
        players.append(player)
        choose_first_play_strategy = random.choice(first_play_strategy_list)
        choose_follow_play_strategy = random.choice(follow_play_strategy_list)
        player.set_strategies(choose_first_play_strategy, choose_follow_play_strategy)
    
    # 运行游戏（静默模式）
    import sys
    from io import StringIO
    old_stdout = sys.stdout
    sys.stdout = StringIO()
    
    try:
        winner = engine.run_game()
    finally:
        sys.stdout = old_stdout
    
    end_time = time.time()
    game_duration = end_time - start_time
    
    # 收集游戏结果
    game_state = engine.game_state
    winner_is_dealer = winner.is_dealer if winner else False
    dealer_id = next((p.player_id for p in players if p.is_dealer), -1)
    
    # 获取获胜玩家的策略信息
    winner_first_play_strategy = None
    winner_follow_play_strategy = None
    if winner:
        if winner.first_play_strategy:
            winner_first_play_strategy = winner.first_play_strategy.get_strategy_name()
        if winner.follow_play_strategy:
            winner_follow_play_strategy = winner.follow_play_strategy.get_strategy_name()
    
    result = GameResult(
        game_id=game_id,
        winner=winner,
        winner_is_dealer=winner_is_dealer,
        remaining_cards=len(game_state.deck),
        total_rounds=game_state.round_number,  
        total_action_turns=game_state.action_turn,
        game_duration=game_duration,
        players_card_counts=[p.get_card_count() for p in players],
        dealer_id=dealer_id,
        winner_first_play_strategy=winner_first_play_strategy,
        winner_follow_play_strategy=winner_follow_play_strategy
    )
    
    return result


class GameSimulator:
    """游戏仿真器"""
    
    def __init__(self, num_players: int = 4):
        """
        初始化仿真器
        
        Args:
            num_players: 玩家数量，默认4人
        """
        self.num_players = num_players
        self.results: List[GameResult] = []
        self.stats = SimulationStats()
    
    def run_single_game(self, game_id: int) -> GameResult:
        """
        运行单局游戏
        
        Args:
            game_id: 游戏ID
            
        Returns:
            游戏结果
        """
        start_time = time.time()
        
        # 创建游戏引擎
        engine = GameEngine()
        
        # 添加玩家
        players = []
        for i in range(self.num_players):
            player = engine.add_player(f"P_{i + 1}")
            players.append(player)
        
        # 运行游戏（静默模式）
        import sys
        from io import StringIO
        old_stdout = sys.stdout
        sys.stdout = StringIO()
        
        try:
            winner = engine.run_game()
        finally:
            sys.stdout = old_stdout
        
        end_time = time.time()
        game_duration = end_time - start_time
        
        # 收集游戏结果
        game_state = engine.game_state
        winner_is_dealer = winner.is_dealer if winner else False
        dealer_id = next((p.player_id for p in players if p.is_dealer), -1)
        
        # 获取获胜玩家的策略信息
        winner_first_play_strategy = None
        winner_follow_play_strategy = None
        if winner:
            if winner.first_play_strategy:
                winner_first_play_strategy = winner.first_play_strategy.get_strategy_name()
            if winner.follow_play_strategy:
                winner_follow_play_strategy = winner.follow_play_strategy.get_strategy_name()
        
        result = GameResult(
            game_id=game_id,
            winner=winner,
            winner_is_dealer=winner_is_dealer,
            remaining_cards=len(game_state.deck),
            total_rounds=game_state.round_number,  
            total_action_turns=game_state.action_turn,
            game_duration=game_duration,
            players_card_counts=[p.get_card_count() for p in players],
            dealer_id=dealer_id,
            winner_first_play_strategy=winner_first_play_strategy,
            winner_follow_play_strategy=winner_follow_play_strategy
        )
        
        return result
    
    def _random_select_play(self, combinations: List) -> Optional:
        """随机选择出牌策略"""
        if not combinations:
            return None
        
        # 随机选择，但有一定概率不出牌
        if random.random() < 0.1:  # 10%概率不出牌
            return None
        
        return random.choice(combinations)
    
    def run_simulation(self, num_games: int, show_progress: bool = True, 
                      use_multiprocessing: bool = False, num_processes: Optional[int] = None) -> SimulationStats:
        """
        运行仿真
        
        Args:
            num_games: 游戏数量
            show_progress: 是否显示进度
            use_multiprocessing: 是否使用多进程并行处理
            num_processes: 进程数量，None表示使用CPU核心数
            
        Returns:
            统计数据
        """
        if use_multiprocessing:
            return self._run_simulation_parallel(num_games, show_progress, num_processes)
        else:
            return self._run_simulation_sequential(num_games, show_progress)
    
    def _run_simulation_sequential(self, num_games: int, show_progress: bool = True) -> SimulationStats:
        """顺序运行仿真"""
        print(f"开始顺序运行 {num_games} 局游戏仿真...")
        start_time = time.time()
        
        self.results = []
        self.stats = SimulationStats()
        
        for i in range(num_games):
            try:
                result = self.run_single_game(i + 1)
                self.results.append(result)
                self._update_stats(result)
                
                if show_progress and (i + 1) % 1000 == 0:
                    print(f"已完成 {i + 1} 局游戏...")
                    
            except Exception as e:
                print(f"游戏 {i + 1} 出现错误: {e}")
                continue
        
        end_time = time.time()
        total_duration = end_time - start_time
        
        # 计算最终统计
        self._calculate_final_stats()
        
        print(f"顺序仿真完成！总耗时: {total_duration:.2f}秒")
        print(f"平均每局游戏耗时: {total_duration/num_games:.4f}秒")
        
        return self.stats
    
    def _run_simulation_parallel(self, num_games: int, show_progress: bool = True, 
                               num_processes: Optional[int] = None) -> SimulationStats:
        """并行运行仿真"""
        if num_processes is None:
            num_processes = mp.cpu_count()
        
        print(f"开始并行运行 {num_games} 局游戏仿真...")
        print(f"使用 {num_processes} 个进程")
        start_time = time.time()
        
        self.results = []
        self.stats = SimulationStats()
        
        # 准备任务参数
        tasks = [(i + 1, self.num_players) for i in range(num_games)]
        
        # 使用进程池并行处理
        with mp.Pool(processes=num_processes) as pool:
            if show_progress:
                # 使用imap_unordered显示进度
                completed = 0
                for result in pool.imap_unordered(_run_single_game_worker, tasks):
                    self.results.append(result)
                    self._update_stats(result)
                    completed += 1
                    
                    if show_progress and completed % 1000 == 0:
                        print(f"已完成 {completed} 局游戏...")
            else:
                # 不使用进度显示，直接收集结果
                results = pool.map(_run_single_game_worker, tasks)
                self.results.extend(results)
                for result in results:
                    self._update_stats(result)
        
        end_time = time.time()
        total_duration = end_time - start_time
        
        # 计算最终统计
        self._calculate_final_stats()
        
        print(f"并行仿真完成！总耗时: {total_duration:.2f}秒")
        print(f"平均每局游戏耗时: {total_duration/num_games:.4f}秒")
        print(f"加速比: {num_games / total_duration:.2f} 局/秒")
        
        return self.stats
    
    def _update_stats(self, result: GameResult) -> None:
        """更新统计数据"""
        self.stats.total_games += 1

        if result.winner:
            self.stats.completed_games += 1
            
            if result.winner_is_dealer:
                self.stats.dealer_wins += 1
            else:
                self.stats.non_dealer_wins += 1
            
            # 胜利者名字分布统计
            winner_name = result.winner.name
            self.stats.winner_name_distribution[winner_name] = \
                self.stats.winner_name_distribution.get(winner_name, 0) + 1
            
            # 胜利者策略分布统计
            if result.winner_first_play_strategy:
                self.stats.winner_first_play_strategy_distribution[result.winner_first_play_strategy] = \
                    self.stats.winner_first_play_strategy_distribution.get(result.winner_first_play_strategy, 0) + 1
            
            if result.winner_follow_play_strategy:
                self.stats.winner_follow_play_strategy_distribution[result.winner_follow_play_strategy] = \
                    self.stats.winner_follow_play_strategy_distribution.get(result.winner_follow_play_strategy, 0) + 1
        else:
            self.stats.no_winner_games += 1
        
        # 剩余牌数分布
        remaining = result.remaining_cards
        self.stats.remaining_cards_distribution[remaining] = \
            self.stats.remaining_cards_distribution.get(remaining, 0) + 1
        
        # 总轮数分布
        rounds = result.total_rounds
        self.stats.total_rounds_distribution[rounds] = \
            self.stats.total_rounds_distribution.get(rounds, 0) + 1
        
    
    def _calculate_final_stats(self) -> None:
        """计算最终统计数据"""
        if self.stats.total_games == 0:
            return
        
        # 计算理论平均胜率 (100% / 玩家数量)
        self.stats.theoretical_win_rate = 100.0 / self.num_players
        
        # 计算平均剩余牌数
        total_remaining = sum(
            cards * count for cards, count in self.stats.remaining_cards_distribution.items()
        )
        self.stats.average_remaining_cards = total_remaining / self.stats.total_games

        # 计算平均回合数
        self.stats.average_turn_number = sum(r.total_action_turns for r in self.results) / self.stats.total_games
        
        # 计算胜率
        if self.stats.completed_games > 0:
            self.stats.dealer_win_rate = self.stats.dealer_wins / self.stats.completed_games
            self.stats.non_dealer_win_rate = self.stats.non_dealer_wins / self.stats.completed_games
            
            # 计算庄家优势 (庄家实际胜率 - 理论胜率)
            dealer_actual_rate = self.stats.dealer_win_rate * 100
            self.stats.dealer_advantage = dealer_actual_rate - self.stats.theoretical_win_rate
        
        # 计算游戏时长统计
        if self.results:
            durations = [r.game_duration for r in self.results]
            self.stats.game_duration_stats = {
                'min': min(durations),
                'max': max(durations),
                'avg': sum(durations) / len(durations)
            }
    
    def print_statistics(self) -> None:
        """打印统计结果"""
        print("\n" + "="*60)
        print("游戏仿真统计结果")
        print("="*60)
        
        print(f"总游戏局数: {self.stats.total_games}")
        print(f"完成游戏局数: {self.stats.completed_games}")
        print(f"未完成游戏局数: {self.stats.no_winner_games}")
        print(f"完成率: {self.stats.completed_games/self.stats.total_games*100:.2f}%")
        
        print(f"\n获胜情况:")
        print(f"庄家获胜: {self.stats.dealer_wins} 局 ({self.stats.dealer_win_rate*100:.2f}%)")
        print(f"非庄家获胜: {self.stats.non_dealer_wins} 局 ({self.stats.non_dealer_win_rate*100:.2f}%)")
        
        # 庄家优势分析
        print(f"\n庄家优势分析:")
        print(f"理论平均胜率: {self.stats.theoretical_win_rate:.2f}% (100% ÷ {self.num_players}人)")
        print(f"庄家实际胜率: {self.stats.dealer_win_rate*100:.2f}%")
        print(f"庄家优势: {self.stats.dealer_advantage:+.2f}%")
        
        if abs(self.stats.dealer_advantage) < 1.0:
            print("  → 庄家优势不明显，游戏相对平衡")
        elif self.stats.dealer_advantage > 0:
            print(f"  → 庄家具有明显优势 (+{self.stats.dealer_advantage:.2f}%)")
        else:
            print(f"  → 庄家处于劣势 ({self.stats.dealer_advantage:.2f}%)")
        
        # 显示胜利者名字分布
        if self.stats.winner_name_distribution:
            print(f"\n胜利者名字分布:")
            sorted_winners = sorted(
                self.stats.winner_name_distribution.items(),
                key=lambda x: x[1], reverse=True
            )
            for winner_name, count in sorted_winners:
                percentage = count / self.stats.completed_games * 100
                print(f"  {winner_name}: {count}局 ({percentage:.2f}%)")
        
        # 显示胜利者首次出牌策略分布
        if self.stats.winner_first_play_strategy_distribution:
            print(f"\n胜利者首次出牌策略分布:")
            sorted_first_strategies = sorted(
                self.stats.winner_first_play_strategy_distribution.items(),
                key=lambda x: x[1], reverse=True
            )
            for strategy_name, count in sorted_first_strategies:
                percentage = count / self.stats.completed_games * 100
                print(f"  {strategy_name}: {count}局 ({percentage:.2f}%)")
        
        # 显示胜利者接牌策略分布
        if self.stats.winner_follow_play_strategy_distribution:
            print(f"\n胜利者接牌策略分布:")
            sorted_follow_strategies = sorted(
                self.stats.winner_follow_play_strategy_distribution.items(),
                key=lambda x: x[1], reverse=True
            )
            for strategy_name, count in sorted_follow_strategies:
                percentage = count / self.stats.completed_games * 100
                print(f"  {strategy_name}: {count}局 ({percentage:.2f}%)")
        
        print(f"\n剩余牌数统计:")
        print(f"平均剩余牌数: {self.stats.average_remaining_cards:.2f}")
        
        # 显示剩余牌数分布（前10个最常见的）
        sorted_remaining = sorted(
            self.stats.remaining_cards_distribution.items(),
            key=lambda x: x[1], reverse=True
        )
        print(f"\n剩余牌数分布 (前10个最常见的):")
        for cards, count in sorted_remaining[:10]:
            percentage = count / self.stats.total_games * 100
            print(f"  {cards}张牌: {count}局 ({percentage:.2f}%)")
        
        # 显示回合数分布（前10个最常见的）
        sorted_rounds = sorted(
            self.stats.total_rounds_distribution.items(),
            key=lambda x: x[1], reverse=True
        )
        print(f"\n游戏回合数分布 (前10个最常见的):")
        for rounds, count in sorted_rounds[:10]:
            percentage = count / self.stats.total_games * 100
            print(f"  {rounds}回合: {count}局 ({percentage:.2f}%)")
        
        if self.stats.game_duration_stats:
            print(f"\n游戏时长统计:")
            print(f"  最短: {self.stats.game_duration_stats['min']:.4f}秒")
            print(f"  最长: {self.stats.game_duration_stats['max']:.4f}秒")
            print(f"  平均: {self.stats.game_duration_stats['avg']:.4f}秒")
    
    def get_detailed_results(self) -> List[GameResult]:
        """获取详细游戏结果"""
        return self.results
    
    def export_results_to_csv(self, filename: str) -> None:
        """导出结果到CSV文件"""
        import csv
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'game_id', 'winner_name', 'winner_is_dealer', 'dealer_id',
                'remaining_cards', 'total_rounds', 'game_duration',
                'winner_first_play_strategy', 'winner_follow_play_strategy'
            ]

            for i in range(self.num_players):
                fieldnames.append(f'player_{i}_cards')

            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for result in self.results:
                row = {
                    'game_id': result.game_id,
                    'winner_name': result.winner.name if result.winner else 'None',
                    'total_action_turns': result.total_action_turns,
                    'winner_is_dealer': result.winner_is_dealer,
                    'dealer_id': result.dealer_id,
                    'remaining_cards': result.remaining_cards,
                    'total_rounds': result.total_rounds,
                    'game_duration': result.game_duration,
                    'winner_first_play_strategy': result.winner_first_play_strategy or 'None',
                    'winner_follow_play_strategy': result.winner_follow_play_strategy or 'None',
                }
                
                # 添加每个玩家的手牌数
                for i in range(self.num_players):
                    if i < len(result.players_card_counts):
                        row[f'player_{i}_cards'] = result.players_card_counts[i]
                    else:
                        row[f'player_{i}_cards'] = 0
                
                writer.writerow(row)
        
        print(f"结果已导出到: {filename}")
