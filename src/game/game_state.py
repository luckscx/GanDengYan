"""
游戏状态管理
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Dict, Any
import random

from .card import Card, create_standard_deck, CardType, Rank
from .card_analyzer import CardAnalyzer, CardCombination


class GamePhase(Enum):
    """游戏阶段"""
    WAITING = "等待开始"
    DEALING = "发牌中"
    PLAYING = "游戏中"
    FINISHED = "游戏结束"


class PlayerAction(Enum):
    """玩家动作"""
    PLAY_CARDS = "出牌"
    PASS = "不出"
    DRAW_CARD = "抽牌"


@dataclass
class Player:
    """玩家类"""
    player_id: int
    name: str
    hand: List[Card] = field(default_factory=list)
    is_dealer: bool = False
    is_active: bool = True
    first_play_strategy: Optional[Any] = None  # 首次出牌策略
    follow_play_strategy: Optional[Any] = None  # 接牌策略
    
    def __post_init__(self):
        # 按牌面值排序手牌
        self.hand.sort(key=lambda c: c.rank.rank_value)
    
    def add_card(self, card: Card) -> None:
        """添加一张牌到手牌"""
        self.hand.append(card)
        self.hand.sort(key=lambda c: c.rank.rank_value)
    
    def remove_cards(self, cards: List[Card]) -> None:
        """从手牌中移除指定的牌"""
        for card in cards:
            if card in self.hand:
                self.hand.remove(card)
        self.hand.sort(key=lambda c: c.rank.rank_value)
    
    def has_cards(self) -> bool:
        """判断是否还有手牌"""
        return len(self.hand) > 0
    
    def get_card_count(self) -> int:
        """获取手牌数量"""
        return len(self.hand)
    
    def set_strategies(self, first_play_strategy: Any, follow_play_strategy: Any) -> None:
        """设置玩家的出牌策略"""
        self.first_play_strategy = first_play_strategy
        self.follow_play_strategy = follow_play_strategy
    
    def get_strategy_for_play(self, is_first_play: bool) -> Optional[Any]:
        """根据是否为首次出牌获取对应策略"""
        if is_first_play:
            return self.first_play_strategy
        else:
            return self.follow_play_strategy
    
    def __str__(self) -> str:
        return f"Player {self.player_id} ({self.name}): {len(self.hand)}张牌"
    
    def __repr__(self) -> str:
        return f"Player(id={self.player_id}, name='{self.name}', cards={len(self.hand)})"


@dataclass
class GameHistory:
    """游戏历史记录"""
    round_number: int
    player_id: int
    action: PlayerAction
    cards_played: Optional[List[Card]] = None
    card_combination: Optional[CardCombination] = None
    cards_drawn: Optional[List[Card]] = None
    
    def __str__(self) -> str:
        if self.action == PlayerAction.PLAY_CARDS:
            return f"第{self.round_number}轮 - 玩家{self.player_id}出牌: {self.card_combination}"
        elif self.action == PlayerAction.PASS:
            return f"第{self.round_number}轮 - 玩家{self.player_id}不出"
        elif self.action == PlayerAction.DRAW_CARD:
            return f"第{self.round_number}轮 - 玩家{self.player_id}抽牌: {len(self.cards_drawn)}张"
        return f"第{self.round_number}轮 - 玩家{self.player_id}未知动作"


@dataclass
class GameState:
    """游戏状态类"""
    players: List[Player] = field(default_factory=list)
    deck: List[Card] = field(default_factory=list)
    discard_pile: List[Card] = field(default_factory=list)  # 保留原始牌列表用于历史记录
    played_cards_stats: Dict[int, int] = field(default_factory=dict)  # 按点数统计已出牌
    current_player_index: int = 0
    last_play: Optional[CardCombination] = None
    phase: GamePhase = GamePhase.WAITING
    round_number: int = 0
    action_turn: int = 0
    history: List[GameHistory] = field(default_factory=list)
    winner: Optional[Player] = None
    analyzer: CardAnalyzer = field(default_factory=CardAnalyzer)
    
    def __post_init__(self):
        """初始化游戏状态"""
        if not self.deck:
            self.deck = create_standard_deck()
            self.shuffle_deck()
    
    def shuffle_deck(self) -> None:
        """洗牌"""
        random.shuffle(self.deck)
    
    def add_player(self, name: str) -> Player:
        """添加玩家"""
        player_id = len(self.players)
        player = Player(player_id=player_id, name=name)
        self.players.append(player)
        return player
    
    def start_game(self) -> None:
        """开始游戏"""
        if len(self.players) < 2 or len(self.players) > 8:
            raise ValueError("游戏需要2-8个玩家")
        
        # 随机选择庄家
        dealer_index = random.randint(0, len(self.players) - 1)
        self.players[dealer_index].is_dealer = True
        self.current_player_index = dealer_index
        
        self.phase = GamePhase.DEALING
        self.deal_cards()
        self.phase = GamePhase.PLAYING
        self.round_number = 1
        self.action_turn = 0
    
    def deal_cards(self) -> None:
        """发牌"""
        if len(self.deck) != 54:
            raise ValueError("牌堆不完整")
        
        # 庄家发6张牌，其他玩家发5张牌
        dealer_cards = 6
        other_cards = 5
        
        # 先给所有玩家发第一轮牌
        for _ in range(other_cards):
            for player in self.players:
                if self.deck:
                    card = self.deck.pop()
                    player.add_card(card)
        
        # 再给庄家多发一张牌
        dealer = next((p for p in self.players if p.is_dealer), None)
        if dealer and self.deck:
            card = self.deck.pop()
            dealer.add_card(card)
    
    def get_current_player(self) -> Player:
        """获取当前玩家"""
        return self.players[self.current_player_index]
    
    def next_player(self) -> None:
        """切换到下一个玩家"""
        self.current_player_index = (self.current_player_index + 1) % len(self.players)
    
    def play_cards(self, player: Player, cards: List[Card]) -> bool:
        """玩家出牌"""
        if not self._validate_play(player, cards):
            return False
        
        # 创建牌型组合
        combination = self._create_combination(cards)
        if combination is None:
            return False
        
        # 检查是否能压过上家
        if self.last_play is not None and not self.analyzer._can_beat(combination, self.last_play):
            return False
        
        # 执行出牌
        player.remove_cards(cards)
        self.discard_pile.extend(cards)
        
        # 更新已出牌统计
        for card in cards:
            rank_value = card.rank.rank_value
            self.played_cards_stats[rank_value] = self.played_cards_stats.get(rank_value, 0) + 1
        
        self.last_play = combination
        
        # 记录历史
        history = GameHistory(
            round_number=self.round_number,
            player_id=player.player_id,
            action=PlayerAction.PLAY_CARDS,
            cards_played=cards.copy(),
            card_combination=combination
        )
        self.history.append(history)
        
        # 检查是否获胜
        if not player.has_cards():
            self.winner = player
            self.phase = GamePhase.FINISHED
            return True
        
        # 切换到下一个玩家
        self.next_player()
        return True
    
    def pass_turn(self, player: Player) -> None:
        """玩家不出牌"""
        history = GameHistory(
            round_number=self.round_number,
            player_id=player.player_id,
            action=PlayerAction.PASS
        )
        self.history.append(history)
        
        # 切换到下一个玩家
        self.next_player()
    
    def draw_card(self, player: Player) -> bool:
        """玩家抽牌"""
        if not self.deck:
            return None
        
        card = self.deck.pop()
        player.add_card(card)
        
        # 记录历史
        history = GameHistory(
            round_number=self.round_number,
            player_id=player.player_id,
            action=PlayerAction.DRAW_CARD,
            cards_drawn=[card]
        )
        self.history.append(history)
        
        return card
    
    def _validate_play(self, player: Player, cards: List[Card]) -> bool:
        """验证出牌是否有效"""
        # 检查玩家是否有这些牌
        for card in cards:
            if card not in player.hand:
                return False
        
        # 检查牌型是否有效
        return self._is_valid_combination(cards)
    
    def _is_valid_combination(self, cards: List[Card]) -> bool:
        """检查牌型组合是否有效"""
        if not cards:
            return False
        
        if len(cards) == 1:
            return True  # 单张
        
        if len(cards) == 2:
            return self.analyzer._find_pairs(cards)  # 对子
        
        if len(cards) >= 3:
            # 检查是否为顺子或炸弹
            return (self.analyzer._find_straights(cards) or 
                    self.analyzer._find_bombs(cards))
        
        return False
    
    def _create_combination(self, cards: List[Card]) -> Optional[CardCombination]:
        """创建牌型组合"""
        if not cards:
            return None
        
        if len(cards) == 1:
            return CardCombination(
                cards=cards,
                card_type=CardType.SINGLE,
                rank_value=cards[0].rank.rank_value
            )
        
        # 尝试识别牌型
        combinations = self.analyzer.analyze_hand(cards)
        for combo in combinations:
            if len(combo.cards) == len(cards):
                return combo
        
        return None
    
    def get_playable_cards(self, player: Player) -> List[CardCombination]:
        """获取玩家可以出的牌型组合"""
        return self.analyzer.find_playable_combinations(player.hand, self.last_play)
    
    def can_player_play(self, player: Player) -> bool:
        """判断玩家是否可以出牌"""
        playable = self.get_playable_cards(player)
        return len(playable) > 0
    
    def get_game_summary(self) -> Dict[str, Any]:
        """获取游戏摘要"""
        return {
            "phase": self.phase.value,
            "round_number": self.round_number,
            "current_player": self.players[self.current_player_index],
            "players": [
                {
                    "id": p.player_id,
                    "name": p.name,
                    "card_count": p.get_card_count(),
                    "is_dealer": p.is_dealer
                }
                for p in self.players
            ],
            "deck_size": len(self.deck),
            "discard_pile_size": len(self.discard_pile),
            "winner": self.winner.name if self.winner else None,
            "last_play": str(self.last_play) if self.last_play else None
        }
    
    def is_game_over(self) -> bool:
        """判断游戏是否结束"""
        return self.phase == GamePhase.FINISHED or self.winner is not None
    
    def get_remaining_cards_count(self) -> int:
        """获取剩余牌数"""
        return len(self.deck)
    
    def get_player_by_id(self, player_id: int) -> Optional[Player]:
        """根据ID获取玩家"""
        for player in self.players:
            if player.player_id == player_id:
                return player
        return None
    
