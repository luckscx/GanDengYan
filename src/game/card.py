"""
扑克牌数据结构定义
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Tuple


class Suit(Enum):
    """花色枚举"""
    SPADES = "♠"    # 黑桃
    HEARTS = "♥"    # 红桃
    DIAMONDS = "♦"  # 方块
    CLUBS = "♣"     # 梅花


class Rank(Enum):
    """牌面值枚举，按干瞪眼规则排序"""
    THREE = (3, "3")
    FOUR = (4, "4")
    FIVE = (5, "5")
    SIX = (6, "6")
    SEVEN = (7, "7")
    EIGHT = (8, "8")
    NINE = (9, "9")
    TEN = (10, "10")
    JACK = (11, "J")
    QUEEN = (12, "Q")
    KING = (13, "K")
    ACE = (14, "A")
    TWO = (15, "2")
    SMALL_JOKER = (16, "小王")
    BIG_JOKER = (17, "大王")

    def __init__(self, rank_value: int, display: str):
        self.rank_value = rank_value
        self.display = display

    def __lt__(self, other: Rank) -> bool:
        return self.rank_value < other.rank_value

    def __le__(self, other: Rank) -> bool:
        return self.rank_value <= other.rank_value

    def __gt__(self, other: Rank) -> bool:
        return self.rank_value > other.rank_value

    def __ge__(self, other: Rank) -> bool:
        return self.rank_value >= other.rank_value


@dataclass(frozen=True)
class Card:
    """扑克牌类"""
    rank: Rank
    suit: Optional[Suit] = None  # 大小王没有花色

    def __post_init__(self):
        """验证牌的有效性"""
        if self.is_joker() and self.suit is not None:
            raise ValueError("大小王不能有花色")
        if not self.is_joker() and self.suit is None:
            raise ValueError("普通牌必须有花色")

    def is_joker(self) -> bool:
        """判断是否为大小王"""
        return self.rank in (Rank.SMALL_JOKER, Rank.BIG_JOKER)

    def is_wild(self) -> bool:
        """判断是否为癞子牌（大小王）"""
        return self.is_joker()

    def __str__(self) -> str:
        if self.is_joker():
            return self.rank.display
        return f"{self.rank.display}{self.suit.value}"

    def __repr__(self) -> str:
        return f"Card({self.rank.display}, {self.suit.value if self.suit else None})"

    def __lt__(self, other: Card) -> bool:
        """比较牌的大小，用于排序"""
        return self.rank < other.rank

    def __le__(self, other: Card) -> bool:
        return self.rank <= other.rank

    def __gt__(self, other: Card) -> bool:
        return self.rank > other.rank

    def __ge__(self, other: Card) -> bool:
        return self.rank >= other.rank

    def __eq__(self, other: Card) -> bool:
        if not isinstance(other, Card):
            return False
        # 在干瞪眼游戏中，同点数的牌相等（不考虑花色）
        return self.rank == other.rank

    def __hash__(self) -> int:
        return hash((self.rank, self.suit))


class CardType(Enum):
    """牌型枚举"""
    SINGLE = "单张"
    PAIR = "对子"
    STRAIGHT = "顺子"
    STRAIGHT_5 = "五连顺"
    STRAIGHT_4 = "四连顺"
    BOMB = "炸弹"
    BOMB_4 = "四炸弹"


@dataclass
class CardCombination:
    """牌型组合"""
    cards: List[Card]
    card_type: CardType
    rank_value: int  # 用于比较的数值

    def __post_init__(self):
        """验证牌型组合的有效性"""
        if not self.cards:
            raise ValueError("牌型组合不能为空")
        
        # 验证牌型
        if self.card_type == CardType.SINGLE and len(self.cards) != 1:
            raise ValueError("单张牌型只能包含一张牌")
        elif self.card_type == CardType.PAIR and len(self.cards) != 2:
            raise ValueError("对子牌型只能包含两张牌")
        elif self.card_type == CardType.STRAIGHT and len(self.cards) < 3:
            raise ValueError("顺子牌型至少需要三张牌")
        elif self.card_type == CardType.BOMB and len(self.cards) < 3:
            raise ValueError("炸弹牌型至少需要三张牌")

    def __str__(self) -> str:
        cards_str = " ".join(str(card) for card in self.cards)
        return f"{self.card_type.value}: {cards_str}"

    def __repr__(self) -> str:
        return f"CardCombination({self.cards}, {self.card_type}, {self.rank_value})"

    def __lt__(self, other: CardCombination) -> bool:
        """比较牌型大小"""
        # 炸弹大于其他牌型
        if self.card_type == CardType.BOMB and other.card_type != CardType.BOMB:
            return False
        if self.card_type != CardType.BOMB and other.card_type == CardType.BOMB:
            return True
        
        # 同类型牌型比较rank_value
        if self.card_type == other.card_type:
            return self.rank_value < other.rank_value
        
        # 不同类型牌型按类型优先级比较
        type_priority = {
            CardType.BOMB_4: 0,
            CardType.BOMB: 1, # 三个牌的炸弹
            CardType.STRAIGHT_5: 2,
            CardType.STRAIGHT_4: 3,
            CardType.STRAIGHT: 4, # 三个牌的顺子
            CardType.PAIR: 5, # 对子
            CardType.SINGLE: 6, # 单张
        }
        return type_priority[self.card_type] > type_priority[other.card_type]

    def __le__(self, other: CardCombination) -> bool:
        return self < other or self == other

    def __gt__(self, other: CardCombination) -> bool:
        return not (self <= other)

    def __ge__(self, other: CardCombination) -> bool:
        return not (self < other)

    def __eq__(self, other: CardCombination) -> bool:
        return (self.card_type == other.card_type and 
                self.rank_value == other.rank_value and
                len(self.cards) == len(other.cards))


def create_standard_deck() -> List[Card]:
    """创建标准54张扑克牌"""
    deck = []
    
    # 添加普通牌 (3-A, 2)
    for suit in Suit:
        for rank in [Rank.THREE, Rank.FOUR, Rank.FIVE, Rank.SIX, Rank.SEVEN, 
                     Rank.EIGHT, Rank.NINE, Rank.TEN, Rank.JACK, Rank.QUEEN, 
                     Rank.KING, Rank.ACE, Rank.TWO]:
            deck.append(Card(rank, suit))
    
    # 添加大小王
    deck.append(Card(Rank.SMALL_JOKER))
    deck.append(Card(Rank.BIG_JOKER))
    
    return deck


def get_card_value(card: Card) -> int:
    """获取牌的数值，用于比较大小"""
    return card.rank.rank_value


def is_valid_straight(cards: List[Card]) -> bool:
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


def is_valid_bomb(cards: List[Card]) -> bool:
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


def is_valid_pair(cards: List[Card]) -> bool:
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
