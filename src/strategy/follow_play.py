"""
接牌策略 - 专门处理接牌时的出牌逻辑
"""

from __future__ import annotations

from typing import List, Optional, Dict, Any

from .base import BaseStrategy
from ..game.game_state import GameState, Player
from ..game.card import CardCombination, CardType


class FollowPlayStrategy(BaseStrategy):
    """接牌策略类"""
    
    def __init__(self):
        """初始化接牌策略"""
        super().__init__()
        self.name = "FollowPlayStrategy"
    
    def select_best_play(
        self, 
        game_state: GameState, 
        player: Player, 
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        """
        选择接牌时的最优组合
        
        接牌策略：
        1. 优先选择刚好能压过的最小牌
        2. 考虑手牌数量，手牌少时更激进
        3. 避免浪费大牌，除非必要
        4. 考虑其他玩家手牌情况
        5. 有时选择不出牌可能是更好的策略
        """
        if not playable_combinations:
            return None
        
        context = self._get_context(game_state, player)
        
        # 如果是首次出牌，不应该使用此策略
        if context['is_first_play']:
            return None
        
        # 判断是否应该不出牌
        if self._should_pass(game_state, player):
            return None
        
        # 评估每个可出的组合
        best_combination = None
        best_score = float('-inf')
        
        for combination in playable_combinations:
            score = self._evaluate_follow_play_combination(combination, context, game_state)
            if score > best_score:
                best_score = score
                best_combination = combination
        
        # 如果所有组合得分都很低，考虑不出牌
        if best_score < self._get_pass_threshold(context):
            return None
        
        return best_combination
    
    def _evaluate_follow_play_combination(
        self, 
        combination: CardCombination, 
        context: Dict[str, Any],
        game_state: GameState
    ) -> float:
        """
        评估接牌组合的得分
        
        Args:
            combination: 要评估的牌型组合
            context: 上下文信息
            game_state: 游戏状态
            
        Returns:
            得分，越高表示越优
        """
        score = 0.0
        hand_size = context['hand_size']
        last_play = game_state.last_play
        
        # 基础得分
        score += self._evaluate_combination(combination, context)
        
        # 接牌特殊考虑
        if last_play:
            # 计算压过强度（刚好能压过 vs 大牌压过）
            overkill_penalty = self._calculate_overkill_penalty(combination, last_play)
            score -= overkill_penalty
            
            # 牌型匹配奖励
            if combination.card_type == last_play.card_type:
                score += 100  # 同牌型接牌更好
        
        # 手牌数量考虑
        if hand_size <= 2:
            # 手牌很少时，必须出牌
            score += 500
        elif hand_size <= 4:
            # 手牌较少时，倾向于出牌
            score += 200
        elif hand_size >= 8:
            # 手牌很多时，更保守
            score -= 100
        
        # 牌型特殊考虑
        if combination.card_type == CardType.SINGLE:
            # 单张接牌，小牌更好
            if combination.rank_value <= 10:
                score += 150
            elif combination.rank_value <= 13:
                score += 100
        
        elif combination.card_type == CardType.PAIR:
            # 对子接牌
            if combination.rank_value <= 10:
                score += 100
            elif combination.rank_value <= 13:
                score += 50
        
        elif combination.card_type in [CardType.STRAIGHT, CardType.STRAIGHT_4, CardType.STRAIGHT_5]:
            # 顺子接牌，小顺子更好
            if combination.rank_value <= 8:
                score += 100
            elif combination.rank_value <= 12:
                score += 50
        
        elif combination.card_type in [CardType.BOMB, CardType.BOMB_4]:
            # 炸弹接牌，需要谨慎
            if hand_size <= 4:
                score += 200  # 手牌少时可以用炸弹
            else:
                score -= 100  # 手牌多时避免用炸弹
        
        # 考虑其他玩家手牌情况
        current_player = context.get('current_player')
        other_players_hand_sizes = []
        if current_player:
            other_players_hand_sizes = [p.get_card_count() for p in game_state.players if p != current_player]
        
        if other_players_hand_sizes:
            min_other_hand_size = min(other_players_hand_sizes)
            if min_other_hand_size <= 2:
                # 有玩家手牌很少，更保守
                score -= 150
            elif min_other_hand_size <= 4:
                # 有玩家手牌较少，适度保守
                score -= 50
        
        return score
    
    def _calculate_overkill_penalty(
        self, 
        combination: CardCombination, 
        last_play: CardCombination
    ) -> float:
        """
        计算过度压过的惩罚分数
        
        Args:
            combination: 当前要出的牌型组合
            last_play: 上家出的牌型组合
            
        Returns:
            惩罚分数，越高表示过度压过越严重
        """
        if not last_play:
            return 0.0
        
        # 计算牌面值差距
        value_diff = combination.rank_value - last_play.rank_value
        
        # 基础惩罚
        penalty = 0.0
        
        if value_diff <= 2:
            # 刚好能压过，奖励
            penalty = -50
        elif value_diff <= 5:
            # 适度压过，轻微惩罚
            penalty = 20
        elif value_diff <= 10:
            # 明显压过，中等惩罚
            penalty = 100
        else:
            # 严重压过，重惩罚
            penalty = 300
        
        # 炸弹压过普通牌型的额外惩罚
        if (combination.card_type in [CardType.BOMB, CardType.BOMB_4] and 
            last_play.card_type not in [CardType.BOMB, CardType.BOMB_4]):
            penalty += 200
        
        return penalty
    
    def _get_pass_threshold(self, context: Dict[str, Any]) -> float:
        """
        获取不出牌的阈值
        
        Args:
            context: 上下文信息
            
        Returns:
            不出牌的阈值分数
        """
        hand_size = context['hand_size']
        
        # 手牌越少，阈值越低（越倾向于出牌）
        if hand_size <= 2:
            return -1000  # 手牌很少时，几乎必须出牌
        elif hand_size <= 4:
            return 0  # 手牌较少时，阈值较低
        elif hand_size <= 6:
            return 100  # 手牌中等时，适度阈值
        else:
            return 200  # 手牌很多时，较高阈值
