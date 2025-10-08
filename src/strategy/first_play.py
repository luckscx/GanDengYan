"""
首次出牌策略 - 专门处理游戏开始时的首次出牌逻辑
"""

from __future__ import annotations

from typing import List, Optional, Dict, Any

from .base import BaseStrategy
from ..game.game_state import GameState, Player
from ..game.card import CardCombination, CardType


class FirstPlayStrategy(BaseStrategy):
    """首次出牌策略类"""
    
    def __init__(self):
        """初始化首次出牌策略"""
        super().__init__()
        self.name = "FirstPlayStrategy"
    
    def select_best_play(
        self, 
        game_state: GameState, 
        player: Player, 
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        """
        选择首次出牌的最优组合
        
        首次出牌策略：
        1. 优先出最小的牌，避免浪费大牌
        2. 优先出单张，其次是小的对子
        3. 避免出炸弹，除非手牌很少
        4. 考虑手牌数量，手牌少时更激进
        """
        if not playable_combinations:
            return None
        
        context = self._get_context(game_state, player)
        
        # 如果不是首次出牌，不应该使用此策略
        if not context['is_first_play']:
            return None
        
        # 过滤掉不适合首次出牌的牌型
        suitable_combinations = self._filter_suitable_for_first_play(playable_combinations, context)
        
        if not suitable_combinations:
            # 如果没有合适的牌型，选择最小的牌
            return min(playable_combinations, key=lambda x: x.rank_value)
        
        # 评估每个组合
        best_combination = None
        best_score = float('-inf')
        
        for combination in suitable_combinations:
            score = self._evaluate_first_play_combination(combination, context)
            if score > best_score:
                best_score = score
                best_combination = combination
        
        return best_combination
    
    def _filter_suitable_for_first_play(
        self, 
        combinations: List[CardCombination], 
        context: Dict[str, Any]
    ) -> List[CardCombination]:
        """
        过滤出适合首次出牌的牌型组合
        
        Args:
            combinations: 所有可出的牌型组合
            context: 上下文信息
            
        Returns:
            适合首次出牌的牌型组合
        """
        suitable = []
        hand_size = context['hand_size']
        
        for combo in combinations:
            # 手牌很少时，可以使用任何牌型
            if hand_size <= 3:
                suitable.append(combo)
                continue
            
            # 手牌较多时，避免使用炸弹
            if combo.card_type in [CardType.BOMB, CardType.BOMB_4]:
                # 除非是很大的炸弹，否则避免
                if combo.rank_value < 10:  # 小炸弹可以出
                    suitable.append(combo)
                continue
            
            # 其他牌型都可以考虑
            suitable.append(combo)
        
        return suitable
    
    def _evaluate_first_play_combination(
        self, 
        combination: CardCombination, 
        context: Dict[str, Any]
    ) -> float:
        """
        评估首次出牌组合的得分
        
        Args:
            combination: 要评估的牌型组合
            context: 上下文信息
            
        Returns:
            得分，越高表示越优
        """
        score = 0.0
        hand_size = context['hand_size']
        
        # 基础得分
        score += self._evaluate_combination(combination, context)
        
        # 首次出牌特殊考虑
        if combination.card_type == CardType.SINGLE:
            # 单张优先，特别是小牌
            score += 300
            if combination.rank_value <= 7:  # 3-7的小牌
                score += 200
            elif combination.rank_value <= 10:  # 8-10的中等牌
                score += 100
        
        elif combination.card_type == CardType.PAIR:
            # 对子次之，小对子更好
            score += 200
            if combination.rank_value <= 8:
                score += 150
            elif combination.rank_value <= 12:
                score += 100
        
        elif combination.card_type in [CardType.STRAIGHT, CardType.STRAIGHT_4, CardType.STRAIGHT_5]:
            # 顺子，小顺子更好
            score += 100
            if combination.rank_value <= 8:
                score += 100
        
        elif combination.card_type in [CardType.BOMB, CardType.BOMB_4]:
            # 炸弹，手牌少时才考虑
            if hand_size <= 4:
                score += 50
            else:
                score -= 200  # 手牌多时避免出炸弹
        
        # 手牌数量调整
        if hand_size <= 3:
            # 手牌很少时，优先出牌
            score += 300
        elif hand_size <= 5:
            # 手牌较少时，适度出牌
            score += 150
        
        return score
