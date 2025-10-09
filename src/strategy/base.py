"""
游戏策略基类 - 定义AI出牌策略的接口和基础逻辑
"""

from __future__ import annotations

from abc import ABC, abstractmethod
import random
from typing import List, Optional, Dict, Any

from ..game.game_state import GameState
from ..game.card import CardCombination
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
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
        """
        选择最优出牌组合
        
        Args:
            game_state: 当前游戏状态
            playable_combinations: 可出的牌型组合列表
            
        Returns:
            最优的牌型组合，如果不出牌则返回None
        """
        pass
    
    def get_strategy_name(self) -> str:
        """获取策略名称"""
        return self.name
    
    def random_select_play(self, playable_combinations: List[CardCombination]) -> Optional[CardCombination]:
        """随机选择一个牌型组合"""
        return random.choice(playable_combinations)
    
