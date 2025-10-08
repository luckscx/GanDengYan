"""
测试游戏引擎
"""

import pytest
import time
from src.game.game_engine import GameEngine
from src.game.game_state import GamePhase


class TestGameEngine:
    """测试GameEngine类"""
    
    def test_game_engine_creation(self):
        """测试创建游戏引擎"""
        engine = GameEngine()
        
        assert engine.game_state is not None
        assert engine.analyzer is not None
        assert engine.rules is not None
        assert not engine.is_running
        assert engine.current_round == 0
    
    def test_add_player(self):
        """测试添加玩家"""
        engine = GameEngine()
        player = engine.add_player("测试玩家")
        
        assert player.name == "测试玩家"
        assert player.player_id == 0
        assert len(engine.game_state.players) == 1
    
    def test_start_game(self):
        """测试开始游戏"""
        engine = GameEngine()
        engine.add_player("玩家1")
        engine.add_player("玩家2")
        
        engine.start_game()
        
        assert engine.is_running
        assert engine.game_state.phase == GamePhase.PLAYING
        assert len(engine.game_state.players) == 2
    
    def test_start_game_insufficient_players(self):
        """测试玩家不足时开始游戏"""
        engine = GameEngine()
        engine.add_player("玩家1")
        
        with pytest.raises(ValueError, match="至少需要2个玩家"):
            engine.start_game()
    
    def test_pause_and_resume_game(self):
        """测试暂停和恢复游戏"""
        engine = GameEngine()
        engine.add_player("玩家1")
        engine.add_player("玩家2")
        engine.start_game()
        
        # 暂停游戏
        engine.pause_game()
        assert not engine.is_running
        
        # 恢复游戏
        engine.resume_game()
        assert engine.is_running
    
    def test_reset_game(self):
        """测试重置游戏"""
        engine = GameEngine()
        engine.add_player("玩家1")
        engine.add_player("玩家2")
        engine.start_game()
        
        # 重置游戏
        engine.reset_game()
        
        assert not engine.is_running
        assert engine.current_round == 0
        assert len(engine.game_state.players) == 0
    
    def test_get_game_status(self):
        """测试获取游戏状态"""
        engine = GameEngine()
        engine.add_player("玩家1")
        engine.add_player("玩家2")
        engine.start_game()
        
        status = engine.get_game_status()
        
        assert "is_running" in status
        assert "current_round" in status
        assert "max_rounds" in status
        assert "game_state" in status
        assert status["is_running"] is True
