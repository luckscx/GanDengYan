"""
游戏策略基类 - 定义AI出牌策略的接口和基础逻辑
"""

from __future__ import annotations

from abc import ABC, abstractmethod
import random
from typing import List, Optional, Dict, Any

from ..game.game_state import GameState
from ..game.card import CardCombination
from ..game.game_state import Player


class BaseStrategy(ABC):
    """游戏策略基类 - 静态逻辑类"""

    name = "BaseStrategy"
    
    def __init__(self):
        """初始化策略"""
    
    def select_best_play(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        if not playable_combinations:
            return None
        
        basic_combination = self.base_first_check(player, playable_combinations)
        if basic_combination:
            return basic_combination
        
        return self._inner_select(game_state, player, playable_combinations)
    
    @abstractmethod
    def _inner_select(self, game_state: GameState, player: Player, playable_combinations: List[CardCombination]) -> Optional[CardCombination]:
        raise NotImplementedError("子类必须实现该方法")

    def get_strategy_name(self) -> str:
        """获取策略名称"""
        return self.name
    
    def random_select_play(self, playable_combinations: List[CardCombination]) -> Optional[CardCombination]:
        """随机选择一个牌型组合"""


        return random.choice(playable_combinations)
    
    def get_max_score_combination(self, playable_combinations: List[CardCombination]) -> Optional[CardCombination]:
        """获取分数最高的牌型组合"""
        if not playable_combinations:
            return None
        
        max_score = 0
        max_combination = None
        for combination in playable_combinations:
            score = self.get_combination_score(combination)
            print(f"combination: {combination}, score: {score}")
            if score > max_score:
                max_score = score
                max_combination = combination

        return max_combination
    
    def base_first_check(self, player: Player, playable_combinations: List[CardCombination]) -> bool:
        player_hand = player.hand
        # 这一手可以直接出完
        for combination in playable_combinations:
            if len(combination.cards) == len(player_hand):
                print(f"可直接出完手牌: {combination}")
                return combination
        return None

    
    def get_combination_score(self, combination: CardCombination) -> int:
        """获取牌型组合的分数"""
        return 0
    
