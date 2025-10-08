"""
游戏策略基类 - 定义AI出牌策略的接口和基础逻辑
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any

from ..game.game_state import GameState, Player
from ..game.card import Card, CardCombination
from ..game.card_analyzer import CardAnalyzer


class BaseStrategy(ABC):
    """游戏策略基类 - 静态逻辑类"""
    
    def __init__(self):
        """初始化策略"""
        self.analyzer = CardAnalyzer()
        self.name = self.__class__.__name__
    
    @abstractmethod
    def select_best_play(
        self, 
        game_state: GameState, 
        player: Player, 
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        """
        选择最优出牌组合
        
        Args:
            game_state: 当前游戏状态
            player: 当前玩家
            playable_combinations: 可出的牌型组合列表
            
        Returns:
            最优的牌型组合，如果不出牌则返回None
        """
        pass
    
    def get_strategy_name(self) -> str:
        """获取策略名称"""
        return self.name
    
    def _evaluate_combination(self, combination: CardCombination, context: Dict[str, Any]) -> float:
        """
        评估牌型组合的得分
        
        Args:
            combination: 要评估的牌型组合
            context: 评估上下文信息
            
        Returns:
            得分，越高表示越优
        """
        score = 0.0
        
        # 基础得分：牌型优先级
        type_scores = {
            'BOMB_4': 1000,
            'BOMB': 800,
            'STRAIGHT_5': 600,
            'STRAIGHT_4': 500,
            'STRAIGHT': 400,
            'PAIR': 200,
            'SINGLE': 100
        }
        score += type_scores.get(combination.card_type.name, 0)
        
        # 牌面值得分（越小越好，因为更容易被接）
        score += (20 - combination.rank_value) * 10
        
        # 手牌数量考虑（手牌越少，越倾向于出牌）
        hand_size = context.get('hand_size', 0)
        if hand_size <= 3:
            score += 200  # 手牌很少时，优先出牌
        elif hand_size <= 5:
            score += 100  # 手牌较少时，适度出牌
        
        return score
    
    def _should_pass(self, game_state: GameState, player: Player) -> bool:
        """
        判断是否应该不出牌
        
        Args:
            game_state: 游戏状态
            player: 当前玩家
            
        Returns:
            是否应该不出牌
        """
        # 如果手牌很少，尽量出牌
        if len(player.hand) <= 2:
            return False
        
        # 如果其他玩家手牌都很少，可能应该保留大牌
        other_players_hand_sizes = [p.get_card_count() for p in game_state.players if p != player]
        if other_players_hand_sizes and min(other_players_hand_sizes) <= 2:
            return True
        
        return False
    
    def _get_context(self, game_state: GameState, player: Player) -> Dict[str, Any]:
        """
        获取策略评估的上下文信息
        
        Args:
            game_state: 游戏状态
            player: 当前玩家
            
        Returns:
            上下文信息字典
        """
        return {
            'hand_size': len(player.hand),
            'round_number': game_state.round_number,
            'other_players_count': len([p for p in game_state.players if p != player]),
            'deck_size': len(game_state.deck),
            'last_play': game_state.last_play,
            'is_first_play': game_state.last_play is None,
            'current_player': player
        }
