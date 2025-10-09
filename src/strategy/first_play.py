"""
首次出牌策略 - 专门处理游戏开始时的首次出牌逻辑
"""

from __future__ import annotations

from typing import List, Optional, Dict, Any

from .base import BaseStrategy
from ..game.game_state import GameState, Player
from ..game.card import CardCombination, CardType


class RandomFirstPlay(BaseStrategy):
    """首次出牌策略类"""

    name = "随机出牌"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        if not playable_combinations:
            return None
        return self.random_select_play(playable_combinations)

# 从单牌里面的最小开始出
class SmallFirstPlay(BaseStrategy):

    name = "SmallFirstPlay"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        
        return self.get_max_score_combination(playable_combinations)

    
    # 牌型越小 分数越高
    def get_combination_score(self, combination: CardCombination) -> int:
        type_score_map = {
            CardType.BOMB_4: 1,
            CardType.BOMB: 2,
            CardType.STRAIGHT_5: 6,
            CardType.STRAIGHT_4: 7,
            CardType.STRAIGHT: 8,
            CardType.PAIR: 9,
            CardType.SINGLE: 10,
        }

        card_value = combination.rank_value 
        if combination.rank_value == 2:
            card_value = 1
        else:
            card_value = 100 - card_value

        return type_score_map[combination.card_type] * 100 + card_value


class MoreCardFirstPlayStrategy(BaseStrategy):

    name = "MoreCardFirstPlay"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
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

class BiggestCardFirstPlayStrategy(BaseStrategy):

    name = "BiggestCardFirstPlay"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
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