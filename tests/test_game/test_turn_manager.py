"""
测试回合管理器
"""

import pytest
from src.game.turn_manager import TurnManager, TurnResult
from src.game.game_state import GameState
from src.game.card import Card, Rank, Suit


class TestTurnManager:
    """测试TurnManager类"""
    
    def test_turn_manager_creation(self):
        """测试创建回合管理器"""
        game_state = GameState()
        turn_manager = TurnManager(game_state)
        
        assert turn_manager.game_state == game_state
        assert turn_manager.analyzer is not None
        assert turn_manager.rules is not None
        assert turn_manager.consecutive_passes == 0
    
    def test_start_turn(self):
        """测试开始回合"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        turn_manager = TurnManager(game_state)
        current_player = game_state.get_current_player()
        
        result = turn_manager.start_turn(current_player)
        
        assert result in [TurnResult.SUCCESS, TurnResult.PASSED, TurnResult.DREW_CARD]
    
    def test_next_player(self):
        """测试切换玩家"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        turn_manager = TurnManager(game_state)
        initial_player = game_state.get_current_player()
        
        next_player = turn_manager.next_player()
        
        assert next_player != initial_player
        assert next_player.player_id == (initial_player.player_id + 1) % 2
    
    def test_get_turn_info(self):
        """测试获取回合信息"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        turn_manager = TurnManager(game_state)
        info = turn_manager.get_turn_info()
        
        assert "current_player" in info
        assert "current_player_index" in info
        assert "consecutive_passes" in info
        assert "round_number" in info
    
    def test_get_player_options(self):
        """测试获取玩家选项"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        turn_manager = TurnManager(game_state)
        current_player = game_state.get_current_player()
        
        options = turn_manager.get_player_options(current_player)
        
        assert "can_play" in options
        assert "playable_combinations" in options
        assert "can_pass" in options
        assert "can_draw" in options
        assert "hand_size" in options
    
    def test_validate_play(self):
        """测试验证出牌"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        turn_manager = TurnManager(game_state)
        current_player = game_state.get_current_player()
        
        # 测试有效出牌
        if current_player.hand:
            card = current_player.hand[0]
            is_valid, violation = turn_manager.validate_play(current_player, [card])
            
            assert isinstance(is_valid, bool)
            if not is_valid:
                assert violation is not None
    
    def test_execute_play(self):
        """测试执行出牌"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        turn_manager = TurnManager(game_state)
        current_player = game_state.get_current_player()
        
        # 测试出牌
        if current_player.hand:
            card = current_player.hand[0]
            result = turn_manager.execute_play(current_player, [card])
            
            assert result in [TurnResult.SUCCESS, TurnResult.FAILED]
    
    def test_execute_pass(self):
        """测试执行跳过"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        turn_manager = TurnManager(game_state)
        current_player = game_state.get_current_player()
        
        result = turn_manager.execute_pass(current_player)
        
        assert result in [TurnResult.SUCCESS, TurnResult.FAILED, TurnResult.PASSED]
    
    def test_execute_draw(self):
        """测试执行抽牌"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        turn_manager = TurnManager(game_state)
        current_player = game_state.get_current_player()
        
        result = turn_manager.execute_draw(current_player)
        
        assert result in [TurnResult.SUCCESS, TurnResult.FAILED, TurnResult.DREW_CARD]
