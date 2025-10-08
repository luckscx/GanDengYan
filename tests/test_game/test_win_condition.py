"""
测试胜负判定系统
"""

import pytest
import time
from src.game.win_condition import WinConditionChecker, WinCondition, GameResult
from src.game.game_state import GameState


class TestWinConditionChecker:
    """测试WinConditionChecker类"""
    
    def test_win_condition_checker_creation(self):
        """测试创建胜负判定器"""
        game_state = GameState()
        checker = WinConditionChecker(game_state)
        
        assert checker.game_state == game_state
        assert checker.start_time is None
        assert checker.max_rounds == 1000
        assert checker.max_duration == 3600
    
    def test_set_start_time(self):
        """测试设置开始时间"""
        game_state = GameState()
        checker = WinConditionChecker(game_state)
        
        start_time = time.time()
        checker.set_start_time(start_time)
        
        assert checker.start_time == start_time
    
    def test_check_win_condition_ongoing(self):
        """测试检查获胜条件 - 游戏进行中"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        checker = WinConditionChecker(game_state)
        result, win_info = checker.check_win_condition()
        
        assert result == GameResult.ONGOING
        assert win_info is None
    
    def test_check_normal_win(self):
        """测试检查正常获胜"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        # 清空一个玩家的手牌
        player1 = game_state.players[0]
        player1.hand.clear()
        
        checker = WinConditionChecker(game_state)
        result, win_info = checker.check_win_condition()
        
        assert result == GameResult.FINISHED
        assert win_info is not None
        assert win_info.winner == player1
        assert win_info.win_condition == WinCondition.NORMAL_WIN
    
    def test_set_max_rounds(self):
        """测试设置最大轮次"""
        game_state = GameState()
        checker = WinConditionChecker(game_state)
        
        checker.set_max_rounds(500)
        assert checker.max_rounds == 500
    
    def test_set_max_duration(self):
        """测试设置最大时长"""
        game_state = GameState()
        checker = WinConditionChecker(game_state)
        
        checker.set_max_duration(1800)  # 30分钟
        assert checker.max_duration == 1800
    
    def test_is_game_over(self):
        """测试判断游戏是否结束"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        checker = WinConditionChecker(game_state)
        
        # 游戏刚开始，应该未结束
        assert not checker.is_game_over()
        
        # 清空一个玩家的手牌
        player1 = game_state.players[0]
        player1.hand.clear()
        
        # 现在应该结束了
        assert checker.is_game_over()
    
    def test_get_winner(self):
        """测试获取获胜者"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        checker = WinConditionChecker(game_state)
        
        # 游戏刚开始，应该没有获胜者
        assert checker.get_winner() is None
        
        # 清空一个玩家的手牌
        player1 = game_state.players[0]
        player1.hand.clear()
        
        # 现在应该有获胜者
        assert checker.get_winner() == player1
    
    def test_get_win_condition(self):
        """测试获取获胜条件"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        checker = WinConditionChecker(game_state)
        
        # 游戏刚开始，应该没有获胜条件
        assert checker.get_win_condition() is None
        
        # 清空一个玩家的手牌
        player1 = game_state.players[0]
        player1.hand.clear()
        
        # 现在应该有获胜条件
        assert checker.get_win_condition() == WinCondition.NORMAL_WIN
    
    def test_get_remaining_time(self):
        """测试获取剩余时间"""
        game_state = GameState()
        checker = WinConditionChecker(game_state)
        
        # 未设置开始时间
        assert checker.get_remaining_time() is None
        
        # 设置开始时间
        start_time = time.time()
        checker.set_start_time(start_time)
        
        remaining = checker.get_remaining_time()
        assert remaining is not None
        assert remaining > 0
        assert remaining <= checker.max_duration
    
    def test_get_remaining_rounds(self):
        """测试获取剩余轮次"""
        game_state = GameState()
        game_state.round_number = 100
        checker = WinConditionChecker(game_state)
        checker.set_max_rounds(1000)
        
        remaining = checker.get_remaining_rounds()
        assert remaining == 900
    
    def test_get_game_progress(self):
        """测试获取游戏进度"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        checker = WinConditionChecker(game_state)
        checker.set_start_time(time.time())
        
        progress = checker.get_game_progress()
        
        assert "round_number" in progress
        assert "max_rounds" in progress
        assert "elapsed_time" in progress
        assert "max_duration" in progress
        assert "remaining_cards" in progress
        assert "active_players" in progress
        assert "progress_percentage" in progress
