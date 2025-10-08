"""
牌型识别和分析系统
"""

from __future__ import annotations

from typing import List, Optional, Dict
from collections import Counter

from .card import Card, CardType, CardCombination, Rank


class CardAnalyzer:
    """牌型分析器"""
    
    def __init__(self):
        self._cache: Dict[tuple, List[CardCombination]] = {}
    
    def analyze_hand(self, cards: List[Card]) -> List[CardCombination]:
        """分析手牌，返回所有可能的牌型组合"""
        if not cards:
            return []
        
        # 使用缓存
        cards_key = tuple(sorted(cards, key=lambda c: c.rank.rank_value))
        if cards_key in self._cache:
            return self._cache[cards_key].copy()
        
        combinations = []
        
        # 分析各种牌型
        combinations.extend(self._find_bombs(cards))
        combinations.extend(self._find_straights(cards))
        combinations.extend(self._find_pairs(cards))
        combinations.extend(self._find_singles(cards))
        
        # 按牌型优先级和大小排序
        combinations.sort(key=lambda x: (self._get_type_priority(x.card_type), -x.rank_value))
        
        # 缓存结果
        self._cache[cards_key] = combinations.copy()
        
        return combinations
    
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
    
    def _find_bombs(self, cards: List[Card]) -> List[CardCombination]:
        """查找所有可能的炸弹"""
        bombs = []
        rank_counts = Counter()
        wild_cards = []
        
        # 统计牌的数量
        for card in cards:
            if card.is_wild():
                wild_cards.append(card)
            else:
                rank_counts[card.rank] += 1
        
        cnt_wild_cards = len(wild_cards)
        # print(f"cnt_wild_cards {cnt_wild_cards}")
        BOMB_CARD_LIMIT = 3
        
        # 查找纯炸弹（不含癞子）
        for rank, count in rank_counts.items():
            if count >= BOMB_CARD_LIMIT:
                bomb_cards = [card for card in cards if card.rank == rank]
                for size in range(3, count + 1):
                    bombs.append(CardCombination(
                        cards=bomb_cards[:size],
                        card_type=CardType.BOMB if size == 3 else CardType.BOMB_4,
                        rank_value=rank.rank_value
                    ))
        
        # 查找带癞子的炸弹
        if cnt_wild_cards > 0:
            for rank, count in rank_counts.items():
                if count + cnt_wild_cards >= BOMB_CARD_LIMIT:
                    bomb_cards = [card for card in cards if card.rank == rank]
                    bomb_cards.extend(wild_cards)
                    
                    for size in range(3, len(bomb_cards)+1):
                        bombs.append(CardCombination(
                            cards=bomb_cards[:size],
                            card_type=CardType.BOMB if size == 3 else CardType.BOMB_4,
                            rank_value=rank.rank_value
                        ))
        
        return bombs
    
    # 使用双指针法
    def _get_unique_ranks(self, cards: List[Card]):
        if not cards:
            return []

        sorted_cards = sorted(cards, key=lambda c: c.rank.rank_value)
        
        write_index = 1

        for i in range(1, len(sorted_cards)):
            if sorted_cards[i] != sorted_cards[i-1]:
                sorted_cards[write_index] = sorted_cards[i]
                write_index +=1
        
        return sorted_cards[:write_index]


    
    def _find_straights(self, cards: List[Card]) -> List[CardCombination]:
        """查找所有可能的顺子"""
        straights = []
        non_wild_cards = []
        wild_cards = []
        for card in cards:
            if card.is_wild():
                wild_cards.append(card)
            else:
                non_wild_cards.append(card)
        
        if not non_wild_cards:
            return straights
        
        sorted_cards = self._get_unique_ranks(non_wild_cards) 
        
        # 查找所有可能的连续序列
        for start_idx in range(len(sorted_cards)):
            for end_idx in range(start_idx + 2, len(sorted_cards) + 1):
                sequence = sorted_cards[start_idx:end_idx]

                # 为避免重复顺子，使用集合去重（用牌rank和癞子数量作为key）
                seen_straights = set()
                if self._can_form_straight(sequence, wild_cards):
                    for length in range(3, 5):
                        if length <= len(sequence) + len(wild_cards):
                            match length:
                                case 3:
                                    card_type = CardType.STRAIGHT
                                case 4:
                                    card_type = CardType.STRAIGHT_4
                                case 5:
                                    card_type = CardType.STRAIGHT_5
                            straight_cards = sequence[:min(length, len(sequence))]
                            needed_wilds = max(0, length - len(straight_cards))
                            straight_cards_with_wild = straight_cards + wild_cards[:needed_wilds]
                            # 用rank和癞子数量作为唯一key
                            key = (
                                tuple(card.rank for card in straight_cards),
                                needed_wilds
                            )
                            if self._is_valid_straight(straight_cards_with_wild) and key not in seen_straights:
                                seen_straights.add(key)
                                straights.append(CardCombination(
                                    cards=straight_cards_with_wild,
                                    card_type=card_type,
                                    rank_value=sequence[0].rank.rank_value
                                ))
        
        return straights
    
    def _can_form_straight(self, sequence: List[Card], wild_cards: List[Card]) -> bool:
        """判断序列是否能形成顺子"""
        if len(sequence) < 2:
            return False
        
        # 检查是否包含2
        if any(card.rank == Rank.TWO for card in sequence):
            return False
        
        # 检查连续性
        gaps = 0
        for i in range(len(sequence) - 1):
            gap = sequence[i + 1].rank.rank_value - sequence[i].rank.rank_value - 1
            gaps += gap
        
        return gaps <= len(wild_cards)
    
    def _find_pairs(self, cards: List[Card]) -> List[CardCombination]:
        """查找所有可能的对子"""
        pairs = []
        rank_counts = Counter()
        wild_cards = []
        
        # 统计牌的数量
        for card in cards:
            if card.is_wild():
                wild_cards.append(card)
            else:
                rank_counts[card.rank] += 1
        
        # 查找纯对子
        for rank, count in rank_counts.items():
            if count >= 2:
                pair_cards = [card for card in cards if card.rank == rank][:2]
                pairs.append(CardCombination(
                    cards=pair_cards,
                    card_type=CardType.PAIR,
                    rank_value=rank.rank_value
                ))
        
        # 查找带癞子的对子
        if wild_cards:
            for rank, count in rank_counts.items():
                if count >= 1 and len(wild_cards) >= 1:
                    pair_cards = [card for card in cards if card.rank == rank][:1]
                    pair_cards.extend(wild_cards[:1])
                    pairs.append(CardCombination(
                        cards=pair_cards,
                        card_type=CardType.PAIR,
                        rank_value=rank.rank_value
                    ))
        
        return pairs
    
    def _find_singles(self, cards: List[Card]) -> List[CardCombination]:
        """查找所有单张牌"""
        singles = []
        last_rank = None
        for card in cards:
            if not card.is_wild() and card.rank.rank_value != last_rank:
                last_rank = card.rank.rank_value
                singles.append(CardCombination(
                    cards=[card],
                    card_type=CardType.SINGLE,
                    rank_value=card.rank.rank_value
                ))
        return singles
    
    def find_playable_combinations(self, hand: List[Card], last_play: Optional[CardCombination] = None) -> List[CardCombination]:
        """查找可以出的牌型组合"""
        all_combinations = self.analyze_hand(hand)
        
        if last_play is None:
            # 首次出牌，返回所有组合
            return all_combinations
        
        # 过滤出能压过上家的牌型
        playable = []
        for combo in all_combinations:
            if self._can_beat(combo, last_play):
                playable.append(combo)
            # TODO 这里可以优化 检查次数，提前退出循环
        
        return playable
    
    def _can_beat(self, combo: CardCombination, last_play: CardCombination) -> bool:
        """判断牌型是否能压过上家"""
        # 炸弹可以压过任何非炸弹牌型
        if combo.card_type == CardType.BOMB_4:
            if last_play.card_type == CardType.BOMB_4:
                return combo.rank_value > last_play.rank_value
            else:
                return True

        if combo.card_type == CardType.BOMB:
            if last_play.card_type == CardType.BOMB_4:
                return False
            elif last_play.card_type == CardType.BOMB:
                return combo.rank_value > last_play.rank_value
            else:
                return True
        
        # 同类型牌型比较
        if combo.card_type == last_play.card_type:
            # 确保rank_value是整数
            combo_rank = combo.rank_value if isinstance(combo.rank_value, int) else combo.rank_value[0]
            last_rank = last_play.rank_value if isinstance(last_play.rank_value, int) else last_play.rank_value[0]
            return combo_rank == last_rank + 1
        
        # 不同类型牌型不能压过
        return False
    
    def get_best_play(self, hand: List[Card], last_play: Optional[CardCombination] = None) -> Optional[CardCombination]:
        """获取最佳出牌选择"""
        playable = self.find_playable_combinations(hand, last_play)
        
        if not playable:
            return None
        
        # 优先选择最小的能压过的牌型
        return min(playable, key=lambda x: x.rank_value)
    
    def get_remaining_cards(self, hand: List[Card], played: List[Card]) -> List[Card]:
        """获取剩余手牌"""
        remaining = hand.copy()
        for card in played:
            if card in remaining:
                remaining.remove(card)
        return remaining
    
    def can_finish_with_one_play(self, hand: List[Card]) -> bool:
        """判断是否一手牌就能出完"""
        combinations = self.analyze_hand(hand)
        
        # 检查是否有能出完所有牌的单一组合
        for combo in combinations:
            if len(combo.cards) == len(hand):
                return True
        
        return False
    
    def get_finishing_combinations(self, hand: List[Card]) -> List[CardCombination]:
        """获取能一手出完的牌型组合"""
        combinations = self.analyze_hand(hand)
        finishing = []
        
        for combo in combinations:
            if len(combo.cards) == len(hand):
                finishing.append(combo)
        
        return finishing
    
    def _is_valid_straight(self, cards: List[Card]) -> bool:
        """判断是否为有效顺子"""
        if len(cards) < 3:
            return False
        
        # 过滤掉癞子牌
        non_wild_cards = [card for card in cards if not card.is_wild()]
        wild_count = len(cards) - len(non_wild_cards)
        
        if not non_wild_cards:
            return False
        
        # 检查是否包含2（2不能参与顺子）
        if any(card.rank == Rank.TWO for card in non_wild_cards):
            return False
        
        # 排序
        sorted_cards = sorted(non_wild_cards)
        
        # 检查连续性
        for i in range(len(sorted_cards) - 1):
            gap = sorted_cards[i + 1].rank.rank_value - sorted_cards[i].rank.rank_value - 1
            if gap > wild_count:
                return False
            wild_count -= gap
        
        return True
    
    def _is_valid_bomb(self, cards: List[Card]) -> bool:
        """判断是否为有效炸弹"""
        if len(cards) < 3:
            return False
        
        # 统计每种牌的数量
        rank_counts = {}
        wild_count = 0
        
        for card in cards:
            if card.is_wild():
                wild_count += 1
            else:
                rank_counts[card.rank] = rank_counts.get(card.rank, 0) + 1
        
        # 检查是否有足够的牌组成炸弹
        max_count = max(rank_counts.values()) if rank_counts else 0
        return max_count + wild_count >= 3
    
    def _is_valid_pair(self, cards: List[Card]) -> bool:
        """判断是否为有效对子"""
        if len(cards) != 2:
            return False
        
        # 统计每种牌的数量
        rank_counts = {}
        wild_count = 0
        
        for card in cards:
            if card.is_wild():
                wild_count += 1
            else:
                rank_counts[card.rank] = rank_counts.get(card.rank, 0) + 1
        
        # 检查是否能组成对子
        max_count = max(rank_counts.values()) if rank_counts else 0
        return max_count + wild_count >= 2
