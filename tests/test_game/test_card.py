"""
测试扑克牌数据结构
"""

import pytest
from src.game.card import Card, Suit, Rank, CardType, CardCombination, create_standard_deck


class TestCard:
    """测试Card类"""
    
    def test_card_creation(self):
        """测试创建扑克牌"""
        card = Card(Rank.ACE, Suit.SPADES)
        assert card.rank == Rank.ACE
        assert card.suit == Suit.SPADES
        assert not card.is_joker()
        assert not card.is_wild()
    
    def test_joker_creation(self):
        """测试创建大小王"""
        small_joker = Card(Rank.SMALL_JOKER)
        big_joker = Card(Rank.BIG_JOKER)
        
        assert small_joker.is_joker()
        assert big_joker.is_joker()
        assert small_joker.is_wild()
        assert big_joker.is_wild()
        assert small_joker.suit is None
        assert big_joker.suit is None
    
    def test_card_comparison(self):
        """测试牌的大小比较"""
        card1 = Card(Rank.THREE, Suit.SPADES)
        card2 = Card(Rank.ACE, Suit.HEARTS)
        card3 = Card(Rank.ACE, Suit.SPADES)
        
        assert card1 < card2
        assert card2 > card1
        assert card2 == card3  # 同点数不同花色相等
    
    def test_card_string_representation(self):
        """测试牌的字符串表示"""
        card = Card(Rank.ACE, Suit.SPADES)
        assert str(card) == "A♠"
        
        joker = Card(Rank.SMALL_JOKER)
        assert str(joker) == "小王"


class TestCardCombination:
    """测试牌型组合"""
    
    def test_single_combination(self):
        """测试单张组合"""
        card = Card(Rank.ACE, Suit.SPADES)
        combo = CardCombination([card], CardType.SINGLE, 14)
        
        assert combo.card_type == CardType.SINGLE
        assert combo.rank_value == 14
        assert len(combo.cards) == 1
    
    def test_pair_combination(self):
        """测试对子组合"""
        card1 = Card(Rank.ACE, Suit.SPADES)
        card2 = Card(Rank.ACE, Suit.HEARTS)
        combo = CardCombination([card1, card2], CardType.PAIR, 14)
        
        assert combo.card_type == CardType.PAIR
        assert combo.rank_value == 14
        assert len(combo.cards) == 2
    
    def test_combination_comparison(self):
        """测试牌型组合比较"""
        single = CardCombination([Card(Rank.THREE, Suit.SPADES)], CardType.SINGLE, 3)
        pair = CardCombination([Card(Rank.ACE, Suit.SPADES), Card(Rank.ACE, Suit.HEARTS)], CardType.PAIR, 14)
        
        assert single < pair
        assert pair > single


class TestDeck:
    """测试牌堆"""
    
    def test_create_standard_deck(self):
        """测试创建标准牌堆"""
        deck = create_standard_deck()
        
        assert len(deck) == 54
        
        # 检查是否有4种花色的A-K
        suits = [Suit.SPADES, Suit.HEARTS, Suit.DIAMONDS, Suit.CLUBS]
        ranks = [Rank.THREE, Rank.FOUR, Rank.FIVE, Rank.SIX, Rank.SEVEN, 
                Rank.EIGHT, Rank.NINE, Rank.TEN, Rank.JACK, Rank.QUEEN, 
                Rank.KING, Rank.ACE, Rank.TWO]
        
        for suit in suits:
            for rank in ranks:
                card = Card(rank, suit)
                assert card in deck
        
        # 检查大小王
        assert Card(Rank.SMALL_JOKER) in deck
        assert Card(Rank.BIG_JOKER) in deck
