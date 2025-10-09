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

    name = "BasicFollowPlay"

    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        if not playable_combinations:
            return None
        
        # 有其他非炸弹牌型就先出其他牌型
        for combination in playable_combinations:
            if combination.card_type != CardType.BOMB and combination.card_type != CardType.BOMB_4:
                return combination
        
        return playable_combinations[0]


class RandomFollow(FollowPlayStrategy):

    name = "RandomFollow"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:

        return self.random_select_play(playable_combinations)
    

class Always2First(BaseStrategy):

    name = "Always2First"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        if not playable_combinations:
            return None
        
        # 有2就先出2
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE and combination.rank_value == 2:
                return combination

        # 有其他非炸弹牌型就先出其他牌型
        for combination in playable_combinations:
            if combination.card_type != CardType.BOMB and combination.card_type != CardType.BOMB_4:
                return combination
        
        return playable_combinations[0]