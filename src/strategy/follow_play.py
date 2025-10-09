"""
接牌策略 - 专门处理接牌时的出牌逻辑
"""

from __future__ import annotations

from typing import List, Optional, Dict, Any
from .base import BaseStrategy
from ..game.game_state import GameState, Player
from ..game.card import CardCombination, CardType

class RandomFollow(BaseStrategy):

    name = "RandomFollowPlay"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:

        return self.random_select_play(playable_combinations)
    

class Always2Follow(BaseStrategy):

    name = "有2就先出2"
    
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
        
        return self.random_select_play(playable_combinations)

class BombFollow(BaseStrategy):

    name = "有炸弹就出炸弹"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        if not playable_combinations:
            return None
        
        for combination in playable_combinations:
            if combination.card_type == CardType.BOMB or combination.card_type == CardType.BOMB_4:
                return combination
        
        return self.random_select_play(playable_combinations)