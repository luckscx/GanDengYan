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
        return self.random_select_play(playable_combinations)

# 从单牌里面的最小开始出
class SmallFirstPlay(BaseStrategy):

    name = "先出最小的单牌"
    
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

    name = "先出牌的数量最多的"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:

        max_cnt = 0

        for combination in playable_combinations:
            if len(combination.cards) > max_cnt:
                max_cnt = len(combination.cards)
                best_combination = combination

        return best_combination

class BiggestCardFirstPlayStrategy(BaseStrategy):

    name = "先出最大的牌"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:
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

class CustomFirstPlayStrategy(BaseStrategy):

    name = "综合出牌规则"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:

        # 有顺子就先出顺子
        for combination in playable_combinations:
            if combination.card_type == CardType.STRAIGHT or combination.card_type == CardType.STRAIGHT_5 or combination.card_type == CardType.STRAIGHT_4:
                return combination

        # 有单3就先出单3
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE and combination.rank_value == 3:
                return combination

        # 有单牌就从大的出
        single_cards = []
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE:
                single_cards.append(combination)
        if single_cards:
            return max(single_cards, key=lambda x: x.rank_value)
        
        return self.random_select_play(playable_combinations)


class CheckPlayedCardsStatsFirstPlayStrategy(BaseStrategy):

    name = "检查已出牌统计"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:

        # 有顺子就先出顺子
        for combination in playable_combinations:
            if combination.card_type == CardType.STRAIGHT or combination.card_type == CardType.STRAIGHT_5 or combination.card_type == CardType.STRAIGHT_4:
                return combination

        # 有对子就先出对子
        for combination in playable_combinations:
            if combination.card_type == CardType.PAIR:
                return combination

        played_cards_stats = game_state.played_cards_stats
        finish_card_map = {}
        for rank_value, count in played_cards_stats.items():
            if count == 4:
                finish_card_map[rank_value] = True
        
        # 优先打已经断门的单牌
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE and combination.rank_value + 1 in finish_card_map:
                print(f"下一张牌已经出完了 所以这张是安全牌: {combination}")
                return combination

        # 上一张已经断了 抓紧跑 
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE and combination.rank_value - 1 in finish_card_map:
                print(f"上一张牌已经出完了 所以这张要尽快出: {combination}")
                return combination

        # 有单3就先出单3
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE and combination.rank_value == 3:
                return combination

        # 有单牌就从大的出
        single_cards = []
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE:
                single_cards.append(combination)
        if single_cards:
            return max(single_cards, key=lambda x: x.rank_value)
        
        return self.random_select_play(playable_combinations)

class BestFirstPlayStrategy(BaseStrategy):

    name = "最佳出牌策略"
    
    def _inner_select(
        self, 
        game_state: GameState, 
        player: Player,
        playable_combinations: List[CardCombination]
    ) -> Optional[CardCombination]:

        # 有顺子就先出顺子
        for combination in playable_combinations:
            if combination.card_type == CardType.STRAIGHT or combination.card_type == CardType.STRAIGHT_5 or combination.card_type == CardType.STRAIGHT_4:
                return combination

        # 有对子就先出对子
        for combination in playable_combinations:
            if combination.card_type == CardType.PAIR:
                return combination

        played_cards_stats = game_state.played_cards_stats
        finish_card_map = {}
        for rank_value, count in played_cards_stats.items():
            if count == 4:
                finish_card_map[rank_value] = True
        
        # 优先打已经断门的单牌
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE and combination.rank_value + 1 in finish_card_map:
                print(f"下一张牌已经出完了 所以这张是安全牌: {combination}")
                return combination

        # 上一张已经断了 抓紧跑 
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE and combination.rank_value - 1 in finish_card_map:
                print(f"上一张牌已经出完了 所以这张要尽快出: {combination}")
                return combination

        # 有单3就先出单3
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE and combination.rank_value == 3:
                return combination

        # 有单牌就从大的出
        single_cards = []
        for combination in playable_combinations:
            if combination.card_type == CardType.SINGLE:
                single_cards.append(combination)
        if single_cards:
            return max(single_cards, key=lambda x: x.rank_value)
        
        return self.random_select_play(playable_combinations)