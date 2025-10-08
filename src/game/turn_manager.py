"""
回合管理器 - 处理玩家轮流出牌逻辑
"""

from __future__ import annotations

from typing import List, Optional, Dict, Any, Callable
from enum import Enum

from .game_state import GameState, Player, PlayerAction, GameHistory
from .card import Card, CardCombination
from .card_analyzer import CardAnalyzer
from .rules import GameRules, RuleViolation


class TurnResult(Enum):
    """回合结果"""
    SUCCESS = "成功"
    FAILED = "失败"
    PASSED = "跳过"
    DREW_CARD = "抽牌"
    FORCED_DRAW = "强制抽牌"
    GAME_OVER = "游戏结束"


class TurnManager:
    """回合管理器"""
    
    def __init__(self, game_state: GameState):
        self.game_state = game_state
        self.analyzer = CardAnalyzer()
        self.rules = GameRules()
        
        # 回合状态
        self.consecutive_passes = 0  # 连续跳过次数
        self.last_play_player_id: Optional[int] = None  # 最后出牌的玩家ID
        self.round_started = False
        
        # 回调函数
        self.on_turn_start: Optional[Callable] = None
        self.on_turn_end: Optional[Callable] = None
        self.on_round_complete: Optional[Callable] = None
    
    def start_turn(self, player: Player) -> TurnResult:
        """开始玩家回合"""
        if self.on_turn_start:
            self.on_turn_start(player, self.game_state)
        
        # 检查玩家是否还有手牌
        if not player.has_cards():
            return TurnResult.GAME_OVER
        
        # 检查是否可以出牌
        playable_combinations = self.analyzer.find_playable_combinations(
            player.hand, self.game_state.last_play
        )
        
        if playable_combinations:
            # 可以出牌
            return self._handle_playable_turn(player, playable_combinations)
        else:
            # 无法出牌，需要抽牌或跳过
            return self._handle_unplayable_turn(player)
    
    def _handle_playable_turn(self, player: Player, combinations: List[CardCombination]) -> TurnResult:
        """处理可以出牌的回合"""
        # 选择最佳出牌策略
        selected_combo = self._select_play_strategy(player, combinations)
        
        if selected_combo:
            # 验证出牌
            is_valid, violation = self.rules.validate_play(
                self.game_state, player, selected_combo.cards
            )
            
            if is_valid:
                # 执行出牌
                success = self.game_state.play_cards(player, selected_combo.cards)
                if success:
                    self._on_successful_play(player, selected_combo)
                    return TurnResult.SUCCESS
                else:
                    return TurnResult.FAILED
            else:
                print(f"出牌验证失败: {violation.value}")
                return TurnResult.FAILED
        else:
            # 选择不出牌
            return self._handle_pass_turn(player)
    
    def _handle_unplayable_turn(self, player: Player) -> TurnResult:
        """处理无法出牌的回合"""
        # 检查是否可以抽牌
        can_draw = self.rules.can_player_draw(self.game_state, player)
        
        if can_draw:
            # 抽牌
            success = self.game_state.draw_card(player)
            if success:
                print(f"玩家 {player.name} 抽了一张牌")
                return TurnResult.DREW_CARD
            else:
                return TurnResult.FAILED
        else:
            # 无法抽牌，跳过
            return self._handle_pass_turn(player)
    
    def _handle_pass_turn(self, player: Player) -> TurnResult:
        """处理跳过回合"""
        self.game_state.pass_turn(player)
        self.consecutive_passes += 1
        print(f"玩家 {player.name} 跳过回合")
        return TurnResult.PASSED
    
    def _on_successful_play(self, player: Player, combo: CardCombination) -> None:
        """处理成功出牌后的逻辑"""
        self.consecutive_passes = 0
        self.last_play_player_id = player.player_id
        
        print(f"玩家 {player.name} 出牌: {combo}")
        
        # 检查是否需要强制抽牌
        if self._should_force_draw():
            self._handle_forced_draw()
    
    def _should_force_draw(self) -> bool:
        """判断是否应该强制抽牌"""
        if self.game_state.last_play is None:
            return False
        
        # 检查是否已经转了一圈回到最后出牌的玩家
        current_index = self.game_state.current_player_index
        last_play_player = self.game_state.get_player_by_id(self.last_play_player_id)
        
        if last_play_player is None:
            return False
        
        last_play_index = self.game_state.players.index(last_play_player)
        return current_index == last_play_index
    
    def _handle_forced_draw(self) -> None:
        """处理强制抽牌"""
        forced_player = self.game_state.get_current_player()
        if forced_player and self.game_state.deck:
            success = self.game_state.draw_card(forced_player)
            if success:
                print(f"玩家 {forced_player.name} 被强制抽牌")
                # 重置最后出牌，开始新的回合
                self.game_state.last_play = None
                self.last_play_player_id = None
    
    def _select_play_strategy(self, player: Player, combinations: List[CardCombination]) -> Optional[CardCombination]:
        """选择出牌策略"""
        if not combinations:
            return None
        
        # 简单策略：优先选择最小的能压过的牌型
        # 但如果有炸弹，优先出炸弹
        bombs = [combo for combo in combinations if combo.card_type.value in ["炸弹", "四炸弹"]]
        if bombs:
            return min(bombs, key=lambda x: x.rank_value)
        
        # 否则选择最小的牌型
        return min(combinations, key=lambda x: x.rank_value)
    
    def next_player(self) -> Player:
        """切换到下一个玩家"""
        self.game_state.next_player()
        return self.game_state.get_current_player()
    
    def is_round_complete(self) -> bool:
        """判断是否完成一轮"""
        # 如果连续跳过次数等于玩家数量，说明一轮结束
        return self.consecutive_passes >= len(self.game_state.players)
    
    def complete_round(self) -> None:
        """完成一轮"""
        if self.on_round_complete:
            self.on_round_complete(self.game_state)
        
        self.consecutive_passes = 0
        self.game_state.round_number += 1
        print(f"第 {self.game_state.round_number} 轮开始")
    
    def get_turn_info(self) -> Dict[str, Any]:
        """获取回合信息"""
        return {
            "current_player": self.game_state.get_current_player().name,
            "current_player_index": self.game_state.current_player_index,
            "consecutive_passes": self.consecutive_passes,
            "last_play_player_id": self.last_play_player_id,
            "last_play": str(self.game_state.last_play) if self.game_state.last_play else None,
            "round_number": self.game_state.round_number
        }
    
    def can_player_play(self, player: Player) -> bool:
        """判断玩家是否可以出牌"""
        return self.rules.can_player_play(self.game_state, player)
    
    def can_player_pass(self, player: Player) -> bool:
        """判断玩家是否可以跳过"""
        return self.rules.can_player_pass(self.game_state, player)
    
    def can_player_draw(self, player: Player) -> bool:
        """判断玩家是否可以抽牌"""
        return self.rules.can_player_draw(self.game_state, player)
    
    def get_player_options(self, player: Player) -> Dict[str, Any]:
        """获取玩家的可选操作"""
        playable_combinations = self.analyzer.find_playable_combinations(
            player.hand, self.game_state.last_play
        )
        
        return {
            "can_play": len(playable_combinations) > 0,
            "playable_combinations": playable_combinations,
            "can_pass": self.can_player_pass(player),
            "can_draw": self.can_player_draw(player),
            "hand_size": len(player.hand)
        }
    
    def validate_play(self, player: Player, cards: List[Card]) -> tuple[bool, Optional[RuleViolation]]:
        """验证出牌是否合法"""
        return self.rules.validate_play(self.game_state, player, cards)
    
    def execute_play(self, player: Player, cards: List[Card]) -> TurnResult:
        """执行出牌"""
        is_valid, violation = self.validate_play(player, cards)
        
        if not is_valid:
            return TurnResult.FAILED
        
        # 创建牌型组合
        combo = self._create_combination(cards)
        if combo is None:
            return TurnResult.FAILED
        
        # 执行出牌
        success = self.game_state.play_cards(player, cards)
        if success:
            self._on_successful_play(player, combo)
            return TurnResult.SUCCESS
        else:
            return TurnResult.FAILED
    
    def execute_pass(self, player: Player) -> TurnResult:
        """执行跳过"""
        if not self.can_player_pass(player):
            return TurnResult.FAILED
        
        return self._handle_pass_turn(player)
    
    def execute_draw(self, player: Player) -> TurnResult:
        """执行抽牌"""
        if not self.can_player_draw(player):
            return TurnResult.FAILED
        
        success = self.game_state.draw_card(player)
        if success:
            return TurnResult.DREW_CARD
        else:
            return TurnResult.FAILED
    
    def _create_combination(self, cards: List[Card]) -> Optional[CardCombination]:
        """创建牌型组合"""
        if not cards:
            return None
        
        if len(cards) == 1:
            from .card import CardType
            return CardCombination(
                cards=cards,
                card_type=CardType.SINGLE,
                rank_value=cards[0].rank.rank_value
            )
        
        # 使用分析器识别牌型
        combinations = self.analyzer.analyze_hand(cards)
        for combo in combinations:
            if len(combo.cards) == len(cards):
                return combo
        
        return None
