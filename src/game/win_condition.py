"""
胜负判定系统
"""

from __future__ import annotations

from typing import List, Optional, Dict, Any, Tuple
from enum import Enum
from dataclasses import dataclass

from .game_state import GameState, Player
from .card import Card


class WinCondition(Enum):
    """获胜条件"""
    NORMAL_WIN = "正常获胜"  # 出完所有手牌
    FORCED_WIN = "强制获胜"  # 其他玩家都放弃
    TIMEOUT_WIN = "超时获胜"  # 游戏超时
    DRAW = "平局"  # 无人获胜


class GameResult(Enum):
    """游戏结果"""
    ONGOING = "进行中"
    FINISHED = "已结束"
    PAUSED = "已暂停"
    ERROR = "错误"


@dataclass
class WinInfo:
    """获胜信息"""
    winner: Optional[Player]
    win_condition: WinCondition
    round_number: int
    total_rounds: int
    remaining_cards: int
    game_duration: float
    statistics: Dict[str, Any]


class WinConditionChecker:
    """胜负判定器"""
    
    def __init__(self, game_state: GameState):
        self.game_state = game_state
        self.start_time: Optional[float] = None
        self.max_rounds = 1000
        self.max_duration = 3600  # 1小时
    
    def set_start_time(self, start_time: float) -> None:
        """设置游戏开始时间"""
        self.start_time = start_time
    
    def check_win_condition(self) -> Tuple[GameResult, Optional[WinInfo]]:
        """检查获胜条件"""
        # 检查是否有玩家获胜
        winner = self._check_normal_win()
        if winner:
            return self._create_win_info(winner, WinCondition.NORMAL_WIN)
        
        # 检查是否达到最大轮次
        if self.game_state.round_number >= self.max_rounds:
            return self._create_win_info(None, WinCondition.TIMEOUT_WIN)
        
        # 检查是否超时
        if self._is_timeout():
            return self._create_win_info(None, WinCondition.TIMEOUT_WIN)
        
        # 检查是否所有玩家都无法出牌
        if self._check_forced_win():
            winner = self._get_forced_winner()
            if winner:
                return self._create_win_info(winner, WinCondition.FORCED_WIN)
        
        # 检查是否平局
        if self._check_draw():
            return self._create_win_info(None, WinCondition.DRAW)
        
        return GameResult.ONGOING, None
    
    def _check_normal_win(self) -> Optional[Player]:
        """检查正常获胜条件（出完所有手牌）"""
        for player in self.game_state.players:
            if not player.has_cards():
                return player
        return None
    
    def _check_forced_win(self) -> bool:
        """检查强制获胜条件（所有玩家都无法出牌）"""
        # 检查是否所有玩家都无法出牌且牌堆已空
        if not self.game_state.deck:
            for player in self.game_state.players:
                if player.has_cards():
                    # 检查玩家是否还有可出的牌
                    if self._can_player_play_any_card(player):
                        return False
            return True
        return False
    
    def _get_forced_winner(self) -> Optional[Player]:
        """获取强制获胜者（手牌最少的玩家）"""
        active_players = [p for p in self.game_state.players if p.has_cards()]
        if not active_players:
            return None
        
        # 找到手牌最少的玩家
        min_cards = min(len(player.hand) for player in active_players)
        winners = [p for p in active_players if len(p.hand) == min_cards]
        
        # 如果有多个玩家手牌数相同，选择第一个
        return winners[0] if winners else None
    
    def _can_player_play_any_card(self, player: Player) -> bool:
        """检查玩家是否可以出任何牌"""
        # 简单检查：如果玩家有手牌，就认为可以出牌
        # 实际实现中应该检查是否有合法的牌型组合
        return len(player.hand) > 0
    
    def _check_draw(self) -> bool:
        """检查是否平局"""
        # 检查是否所有玩家手牌数相同且都无法出牌
        if not self.game_state.deck:
            hand_sizes = [len(player.hand) for player in self.game_state.players if player.has_cards()]
            if len(set(hand_sizes)) == 1 and hand_sizes[0] > 0:
                return True
        return False
    
    def _is_timeout(self) -> bool:
        """检查是否超时"""
        if self.start_time is None:
            return False
        
        import time
        current_time = time.time()
        return (current_time - self.start_time) > self.max_duration
    
    def _create_win_info(self, winner: Optional[Player], condition: WinCondition) -> Tuple[GameResult, WinInfo]:
        """创建获胜信息"""
        import time
        current_time = time.time()
        game_duration = (current_time - self.start_time) if self.start_time else 0
        
        statistics = self._calculate_statistics()
        
        win_info = WinInfo(
            winner=winner,
            win_condition=condition,
            round_number=self.game_state.round_number,
            total_rounds=self.game_state.round_number,
            remaining_cards=len(self.game_state.deck),
            game_duration=game_duration,
            statistics=statistics
        )
        
        return GameResult.FINISHED, win_info
    
    def _calculate_statistics(self) -> Dict[str, Any]:
        """计算游戏统计信息"""
        stats = {
            "total_players": len(self.game_state.players),
            "active_players": len([p for p in self.game_state.players if p.has_cards()]),
            "total_rounds": self.game_state.round_number,
            "remaining_cards": len(self.game_state.deck),
            "discard_pile_size": len(self.game_state.discard_pile),
            "total_actions": len(self.game_state.history),
            "player_statistics": {}
        }
        
        # 计算每个玩家的统计信息
        for player in self.game_state.players:
            player_stats = self._calculate_player_statistics(player)
            stats["player_statistics"][player.name] = player_stats
        
        return stats
    
    def _calculate_player_statistics(self, player: Player) -> Dict[str, Any]:
        """计算单个玩家的统计信息"""
        # 统计玩家的出牌次数
        play_count = 0
        pass_count = 0
        draw_count = 0
        
        for history in self.game_state.history:
            if history.player_id == player.player_id:
                if history.action.value == "出牌":
                    play_count += 1
                elif history.action.value == "不出":
                    pass_count += 1
                elif history.action.value == "抽牌":
                    draw_count += 1
        
        return {
            "player_id": player.player_id,
            "name": player.name,
            "is_dealer": player.is_dealer,
            "remaining_cards": len(player.hand),
            "play_count": play_count,
            "pass_count": pass_count,
            "draw_count": draw_count,
            "total_actions": play_count + pass_count + draw_count
        }
    
    def get_game_progress(self) -> Dict[str, Any]:
        """获取游戏进度信息"""
        import time
        current_time = time.time()
        elapsed_time = (current_time - self.start_time) if self.start_time else 0
        
        return {
            "round_number": self.game_state.round_number,
            "max_rounds": self.max_rounds,
            "elapsed_time": elapsed_time,
            "max_duration": self.max_duration,
            "remaining_cards": len(self.game_state.deck),
            "active_players": len([p for p in self.game_state.players if p.has_cards()]),
            "progress_percentage": min(100, (self.game_state.round_number / self.max_rounds) * 100)
        }
    
    def set_max_rounds(self, max_rounds: int) -> None:
        """设置最大轮次"""
        self.max_rounds = max_rounds
    
    def set_max_duration(self, max_duration: float) -> None:
        """设置最大游戏时长（秒）"""
        self.max_duration = max_duration
    
    def is_game_over(self) -> bool:
        """判断游戏是否结束"""
        result, _ = self.check_win_condition()
        return result != GameResult.ONGOING
    
    def get_winner(self) -> Optional[Player]:
        """获取获胜者"""
        result, win_info = self.check_win_condition()
        if result == GameResult.FINISHED and win_info:
            return win_info.winner
        return None
    
    def get_win_condition(self) -> Optional[WinCondition]:
        """获取获胜条件"""
        result, win_info = self.check_win_condition()
        if result == GameResult.FINISHED and win_info:
            return win_info.win_condition
        return None
    
    def get_remaining_time(self) -> Optional[float]:
        """获取剩余时间"""
        if self.start_time is None:
            return None
        
        import time
        current_time = time.time()
        elapsed = current_time - self.start_time
        remaining = self.max_duration - elapsed
        return max(0, remaining)
    
    def get_remaining_rounds(self) -> int:
        """获取剩余轮次"""
        remaining = self.max_rounds - self.game_state.round_number
        return max(0, remaining)
