"""
干瞪眼游戏规则实现
"""

from __future__ import annotations

from typing import List, Optional, Tuple
from enum import Enum

from .card import Card, CardType, CardCombination, Rank
from .card_analyzer import CardAnalyzer
from .game_state import GameState, Player, PlayerAction


class RuleViolation(Enum):
    """规则违反类型"""
    INVALID_CARDS = "无效的牌"
    INVALID_COMBINATION = "无效的牌型组合"
    CANNOT_BEAT = "无法压过上家"
    NOT_PLAYER_TURN = "不是该玩家的回合"
    CARDS_NOT_IN_HAND = "手牌中没有这些牌"
    INVALID_ACTION = "无效的动作"


class GameRules:
    """游戏规则验证器"""
    
    def __init__(self):
        self.analyzer = CardAnalyzer()
    
    def validate_play(self, game_state: GameState, player: Player, cards: List[Card]) -> Tuple[bool, Optional[RuleViolation]]:
        """验证出牌是否合法"""
        
        # 检查是否是当前玩家的回合
        if game_state.get_current_player() != player:
            return False, RuleViolation.NOT_PLAYER_TURN
        
        # 检查玩家是否有这些牌
        if not self._player_has_cards(player, cards):
            return False, RuleViolation.CARDS_NOT_IN_HAND
        
        # 检查牌型组合是否有效
        if not self._is_valid_combination(cards):
            return False, RuleViolation.INVALID_COMBINATION
        
        # 检查是否能压过上家
        if game_state.last_play is not None:
            combination = self._create_combination(cards)
            if combination is None or not self.analyzer._can_beat(combination, game_state.last_play):
                return False, RuleViolation.CANNOT_BEAT
        
        return True, None
    
    def validate_pass(self, game_state: GameState, player: Player) -> Tuple[bool, Optional[RuleViolation]]:
        """验证不出牌是否合法"""
        
        # 检查是否是当前玩家的回合
        if game_state.get_current_player() != player:
            return False, RuleViolation.NOT_PLAYER_TURN
        
        return True, None
    
    def validate_draw_card(self, game_state: GameState, player: Player) -> Tuple[bool, Optional[RuleViolation]]:
        """验证抽牌是否合法"""
        
        # 检查是否是当前玩家的回合
        if game_state.get_current_player() != player:
            return False, RuleViolation.NOT_PLAYER_TURN
        
        # 检查牌堆是否还有牌
        if not game_state.deck:
            return False, RuleViolation.INVALID_ACTION
        
        return True, None
    
    def _player_has_cards(self, player: Player, cards: List[Card]) -> bool:
        """检查玩家是否有指定的牌"""
        player_cards = player.hand.copy()
        
        for card in cards:
            if card not in player_cards:
                return False
            player_cards.remove(card)
        
        return True
    
    def _is_valid_combination(self, cards: List[Card]) -> bool:
        """检查牌型组合是否有效"""
        if not cards:
            return False
        
        if len(cards) == 1:
            return True  # 单张总是有效的
        
        if len(cards) == 2:
            return self._is_valid_pair(cards)
        
        if len(cards) >= 3:
            return self._is_valid_straight(cards) or self._is_valid_bomb(cards)
        
        return False
    
    def _create_combination(self, cards: List[Card]) -> Optional[CardCombination]:
        """创建牌型组合"""
        if not cards:
            return None
        
        if len(cards) == 1:
            return CardCombination(
                cards=cards,
                card_type=CardType.SINGLE,
                rank_value=cards[0].rank.value
            )
        
        # 尝试识别牌型
        combinations = self.analyzer.analyze_hand(cards)
        for combo in combinations:
            if len(combo.cards) == len(cards):
                return combo
        
        return None
    
    def get_legal_plays(self, game_state: GameState, player: Player) -> List[CardCombination]:
        """获取玩家的合法出牌选择"""
        if game_state.get_current_player() != player:
            return []
        
        return self.analyzer.find_playable_combinations(player.hand, game_state.last_play)
    
    def can_player_play(self, game_state: GameState, player: Player) -> bool:
        """判断玩家是否可以出牌"""
        legal_plays = self.get_legal_plays(game_state, player)
        return len(legal_plays) > 0
    
    def can_player_pass(self, game_state: GameState, player: Player) -> bool:
        """判断玩家是否可以不出牌"""
        return game_state.get_current_player() == player
    
    def can_player_draw(self, game_state: GameState, player: Player) -> bool:
        """判断玩家是否可以抽牌"""
        return (game_state.get_current_player() == player and 
                len(game_state.deck) > 0)
    
    def should_force_draw(self, game_state: GameState) -> bool:
        """判断是否应该强制抽牌（一圈没人能接）"""
        if game_state.last_play is None:
            return False
        
        # 检查是否已经转了一圈
        current_index = game_state.current_player_index
        last_play_player = None
        
        # 找到最后出牌的玩家
        for history in reversed(game_state.history):
            if (history.action == PlayerAction.PLAY_CARDS):

                last_play_player = game_state.get_player_by_id(history.player_id)

                if history.card_combination != game_state.last_play:
                    print(f"ERROR: history.card_combination != game_state.last_play, history: {history}, game_state: {game_state}")
                    break
                break
        
        if last_play_player is None:
            print(f"ERROR: last_play_player is None, game_state: {game_state}")
            return False
        
        # 检查是否已经转了一圈回到最后出牌的玩家
        last_play_index = game_state.players.index(last_play_player)
        return current_index == last_play_index
    
    def get_forced_draw_player(self, game_state: GameState) -> Optional[Player]:
        """获取需要强制抽牌的玩家"""
        if not self.should_force_draw(game_state):
            return None
        
        return game_state.get_current_player()
    
    def validate_game_start(self, players: List[Player]) -> Tuple[bool, Optional[str]]:
        """验证游戏是否可以开始"""
        if len(players) < 2:
            return False, "至少需要2个玩家"
        
        if len(players) > 6:
            return False, "最多只能有6个玩家"
        
        return True, None
    
    def validate_deal(self, deck: List[Card], players: List[Player]) -> Tuple[bool, Optional[str]]:
        """验证发牌是否合法"""
        if len(deck) != 54:
            return False, "牌堆不完整，应该有54张牌"
        
        # 计算需要的牌数
        dealer_cards = 6
        other_cards = 5
        total_needed = dealer_cards + other_cards * (len(players) - 1)
        
        if total_needed > 54:
            return False, f"玩家太多，需要{total_needed}张牌但只有54张"
        
        return True, None
    
    def get_card_rank_value(self, card: Card) -> int:
        """获取牌的排序值"""
        return card.rank.rank_value
    
    def compare_cards(self, card1: Card, card2: Card) -> int:
        """比较两张牌的大小，返回-1, 0, 1"""
        if card1.rank.rank_value < card2.rank.rank_value:
            return -1
        elif card1.rank.rank_value > card2.rank.rank_value:
            return 1
        else:
            return 0
    
    def is_bomb(self, cards: List[Card]) -> bool:
        """判断是否为炸弹"""
        return self._is_valid_bomb(cards)
    
    def is_straight(self, cards: List[Card]) -> bool:
        """判断是否为顺子"""
        return self._is_valid_straight(cards)
    
    def is_pair(self, cards: List[Card]) -> bool:
        """判断是否为对子"""
        return self._is_valid_pair(cards)
    
    def is_single(self, cards: List[Card]) -> bool:
        """判断是否为单张"""
        return len(cards) == 1
    
    def get_combination_type(self, cards: List[Card]) -> Optional[CardType]:
        """获取牌型类型"""
        if self.is_single(cards):
            return CardType.SINGLE
        elif self.is_pair(cards):
            return CardType.PAIR
        elif self.is_straight(cards):
            return CardType.STRAIGHT
        elif self.is_bomb(cards):
            return CardType.BOMB
        else:
            return None
    
    def get_combination_rank(self, cards: List[Card]) -> Optional[int]:
        """获取牌型的比较值"""
        if not cards:
            return None
        
        combo_type = self.get_combination_type(cards)
        if combo_type is None:
            return None
        
        if combo_type == CardType.SINGLE:
            return cards[0].rank.rank_value
        elif combo_type == CardType.PAIR:
            # 对子的比较值是最高的牌面值
            return max(card.rank.rank_value for card in cards)
        elif combo_type == CardType.STRAIGHT:
            # 顺子的比较值是最小的牌面值
            non_wild = [card for card in cards if not card.is_wild()]
            if non_wild:
                return min(card.rank.rank_value for card in non_wild)
            return None
        elif combo_type == CardType.BOMB:
            # 炸弹的比较值是牌面值
            non_wild = [card for card in cards if not card.is_wild()]
            if non_wild:
                return non_wild[0].rank.rank_value
            return None
        
        return None
    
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
