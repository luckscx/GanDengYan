"""
游戏引擎 - 控制游戏主循环和流程
"""

from __future__ import annotations

from typing import List, Optional, Dict, Any, Callable

from .game_state import GameState, Player, GamePhase, PlayerAction, GameHistory
from .card import Card, CardCombination
from .card_analyzer import CardAnalyzer
from .rules import GameRules


class GameEngine:
    """游戏引擎类"""
    
    def __init__(self):
        self.game_state = GameState()
        self.analyzer = CardAnalyzer()
        self.rules = GameRules()
        self.is_running = False
        self.max_turn_limit = 500  # 防止无限循环
        
        # 回调函数
        self.on_game_start: Optional[Callable] = None
        self.on_turn_start: Optional[Callable] = None
        self.on_card_played: Optional[Callable] = None
        self.on_game_end: Optional[Callable] = None
        self.on_error: Optional[Callable] = None
    
    def add_player(self, name: str) -> Player:
        """添加玩家"""
        return self.game_state.add_player(name)
    
    def set_player_strategies(self, player: Player, first_play_strategy: Any, follow_play_strategy: Any) -> None:
        """为玩家设置出牌策略"""
        player.set_strategies(first_play_strategy, follow_play_strategy)
    
    def start_game(self) -> None:
        """开始游戏"""
        if len(self.game_state.players) < 2:
            raise ValueError("至少需要2个玩家才能开始游戏")
        
        self.game_state.start_game()
        self.is_running = True
        
        if self.on_game_start:
            self.on_game_start(self.game_state)
        
        print(f"游戏开始！当前玩家: {self.game_state.get_current_player().name}")
    
    def run_game(self) -> Optional[Player]:
        """运行游戏主循环"""
        if not self.is_running:
            self.start_game()
        
        while self.is_running and self.game_state.action_turn < self.max_turn_limit:
            try:
                winner = self._play_turn()
                if winner:
                    self._end_game(winner)
                    return winner
            except Exception as e:
                if self.on_error:
                    self.on_error(e)
                else:
                    print(f"游戏错误: {e}")
                break
        
        if self.game_state.action_turn >= self.max_turn_limit:
            print("游戏达到最大回合限制，强制结束")
            self._end_game(None)
        
        return None
    
    def _play_turn(self) -> Optional[Player]:
        """执行一轮回合操作"""
        current_player = self.game_state.get_current_player()
        
        if self.on_turn_start:
            self.on_turn_start(current_player, self.game_state)

        # 先检查是否需要强制抽牌（已转了一圈没人能接）
        if self.rules.should_force_draw(self.game_state):
            print(f"需要强制抽牌")
            forced_player = self.rules.get_forced_draw_player(self.game_state)
            if forced_player and self.game_state.deck:
                card = self.game_state.draw_card(forced_player)
                if card:
                    print(f"{forced_player.name} 补牌 {card} now: {forced_player.hand}")
                else:
                    print(f"{forced_player.name} 补牌失败 {forced_player.hand}")
                # 重置最后出牌
                self.game_state.last_play = None
                self.game_state.round_number += 1
            else:
                print(f"无法强制抽牌")
                if not self.game_state.deck:
                    print(f"牌堆已空，无法强制抽牌")
                    self._end_game(None)
                    return None
        
        # 检查玩家是否可以出牌
        playable_combinations = self.analyzer.find_playable_combinations(
            current_player.hand, self.game_state.last_play
        )
        
        if playable_combinations:
            # 玩家可以出牌，使用AI策略选择出牌
            selected_combo = self._select_best_play(playable_combinations)
            if selected_combo:
                success = self.game_state.play_cards(current_player, selected_combo.cards)
                if success:
                    if self.on_card_played:
                        self.on_card_played(current_player, selected_combo, self.game_state)
                    
                    # 检查是否获胜
                    if not current_player.has_cards():
                        return current_player
                else:
                    print(f"玩家 {current_player.name} 出牌失败")
                    # 出牌失败，跳过
                    self.game_state.pass_turn(current_player)
            else:
                # 无法出牌，跳过
                self.game_state.pass_turn(current_player)
        else:
            print(f"{current_player.name} Pass {current_player.hand}")
            # 无法出牌，跳过
            self.game_state.pass_turn(current_player)
        
        
        # 增加轮数计数器
        self.game_state.action_turn += 1
        
        return None
    
    def _select_best_play(self, combinations: List[CardCombination]) -> Optional[CardCombination]:
        """选择最佳出牌策略"""
        if not combinations:
            return None
        
        current_player = self.game_state.get_current_player()
        is_first_play = self.game_state.last_play is None
        
        # 获取当前玩家的对应策略
        strategy = current_player.get_strategy_for_play(is_first_play)
        
        if strategy:
            res = strategy.select_best_play(
                self.game_state, 
                current_player,
                combinations
            )
            print(f"使用策略 {strategy.get_strategy_name()} 选择出牌: {combinations} 结果: {res}")
            return res
        else:
            # 如果没有策略，使用简单策略：优先选择最小的能压过的牌型
            return min(combinations, key=lambda x: x.rank_value)
    
    def _end_game(self, winner: Optional[Player]) -> None:
        """结束游戏"""
        self.is_running = False
        self.game_state.phase = GamePhase.FINISHED
        self.game_state.winner = winner
        
        if self.on_game_end:
            self.on_game_end(winner, self.game_state)
        
        if winner:
            print(f"游戏结束！获胜者: {winner.name}")
        else:
            print("游戏结束！无人获胜")
    
    def get_game_status(self) -> Dict[str, Any]:
        """获取游戏状态"""
        return {
            "is_running": self.is_running,
            "current_round": self.game_state.round_number,
            "game_state": self.game_state.get_game_summary()
        }
    
    
    def pause_game(self) -> None:
        """暂停游戏"""
        self.is_running = False
        print("游戏已暂停")
    
    def resume_game(self) -> None:
        """恢复游戏"""
        if self.game_state.phase == GamePhase.PLAYING:
            self.is_running = True
            print("游戏已恢复")
        else:
            print("游戏未在运行状态，无法恢复")
    
    def reset_game(self) -> None:
        """重置游戏"""
        self.game_state = GameState()
        self.is_running = False
        print("游戏已重置")
