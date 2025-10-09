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
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        if not playable_combinations:
            return None
        return self.random_select_play(playable_combinations)


class RandomFirstPlayStrategy(BaseStrategy):
    """首次出牌策略类"""
    
    def __init__(self):
        """初始化首次出牌策略"""
        super().__init__()
        self.name = "RandomFirstPlay"
    
    def select_best_play(
        self, 
        game_state: GameState, 
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        if not playable_combinations:
            return None
        
        return self.random_select_play(playable_combinations)


# 从单牌里面的最小开始出
class Always3FirstPlayStrategy(FirstPlayStrategy):
    def __init__(self):
        super().__init__()
        self.name = "Always3FirstPlay"
    
    def select_best_play(
        self, 
        game_state: GameState, 
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        if not playable_combinations:
            return None

        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE and combination.rank_value == 3:
                return combination
        
        return self.random_select_play(playable_combinations)


class MoreCardFirstPlayStrategy(FirstPlayStrategy):
    def __init__(self):
        super().__init__()
        self.name = "MoreCardFirstPlay"
    
    def select_best_play(
        self, 
        game_state: GameState, 
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        if not playable_combinations:
            return None
        
        max_cnt = 0

        for combination in playable_combinations:
            if len(combination.cards) > max_cnt:
                max_cnt = len(combination.cards)
                best_combination = combination

        return best_combination

class BiggestCardFirstPlayStrategy(FirstPlayStrategy):
    def __init__(self):
        super().__init__()
        self.name = "BiggestCardFirstPlay"
    
    def select_best_play(
        self, 
        game_state: GameState, 
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        if not playable_combinations:
            return None
        
        # 按牌型优先级和大小排序
        playable_combinations.sort(key=lambda x: (self._get_type_priority(x.card_type), -x.rank_value))
        
        return playable_combinations[0]
    
    def _get_type_priority(self, card_type: CardType) -> int:
        """获取牌型优先级，数值越小优先级越高"""
        priority_map = {
            CardType.BOMB_4: 0,
            CardType.BOMB: 1,
            CardType.STRAIGHT_5: 3,
            CardType.STRAIGHT_4: 4,
            CardType.STRAIGHT: 5,
            CardType.PAIR: 6,
            CardType.SINGLE: 7,
        }
        return priority_map[card_type]