"""
测试游戏状态管理
"""

import pytest
from src.game.game_state import GameState, Player, GamePhase, PlayerAction
from src.game.card import Card, Rank, Suit


class TestPlayer:
    """测试Player类"""
    
    def test_player_creation(self):
        """测试创建玩家"""
        player = Player(player_id=0, name="测试玩家")
        
        assert player.player_id == 0
        assert player.name == "测试玩家"
        assert len(player.hand) == 0
        assert not player.is_dealer
        assert player.is_active
    
    def test_add_card(self):
        """测试添加牌"""
        player = Player(player_id=0, name="测试玩家")
        card = Card(Rank.ACE, Suit.SPADES)
        
        player.add_card(card)
        assert len(player.hand) == 1
        assert card in player.hand
    
    def test_remove_cards(self):
        """测试移除牌"""
        player = Player(player_id=0, name="测试玩家")
        card1 = Card(Rank.ACE, Suit.SPADES)
        card2 = Card(Rank.KING, Suit.HEARTS)
        
        player.add_card(card1)
        player.add_card(card2)
        
        player.remove_cards([card1])
        assert len(player.hand) == 1
        assert card1 not in player.hand
        assert card2 in player.hand


class TestGameState:
    """测试GameState类"""
    
    def test_game_state_creation(self):
        """测试创建游戏状态"""
        game_state = GameState()
        
        assert len(game_state.players) == 0
        assert len(game_state.deck) == 54
        assert game_state.phase == GamePhase.WAITING
        assert game_state.current_player_index == 0
        assert game_state.last_play is None
    
    def test_add_player(self):
        """测试添加玩家"""
        game_state = GameState()
        player = game_state.add_player("玩家1")
        
        assert len(game_state.players) == 1
        assert player.name == "玩家1"
        assert player.player_id == 0
    
    def test_start_game(self):
        """测试开始游戏"""
        game_state = GameState()
        
        # 添加玩家
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        
        # 开始游戏
        game_state.start_game()
        
        assert game_state.phase == GamePhase.PLAYING
        assert len(game_state.players) == 2
        
        # 检查发牌
        dealer = None
        for player in game_state.players:
            if player.is_dealer:
                dealer = player
                assert len(player.hand) == 6
            else:
                assert len(player.hand) == 5
        
        assert dealer is not None
    
    def test_get_current_player(self):
        """测试获取当前玩家"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        current_player = game_state.get_current_player()
        assert current_player is not None
        assert current_player.player_id == game_state.current_player_index
    
    def test_next_player(self):
        """测试切换玩家"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.add_player("玩家3")
        game_state.start_game()
        
        initial_index = game_state.current_player_index
        game_state.next_player()
        
        assert game_state.current_player_index == (initial_index + 1) % 3
    
    def test_game_summary(self):
        """测试游戏摘要"""
        game_state = GameState()
        game_state.add_player("玩家1")
        game_state.add_player("玩家2")
        game_state.start_game()
        
        summary = game_state.get_game_summary()
        
        assert "phase" in summary
        assert "players" in summary
        assert "current_player" in summary
        assert len(summary["players"]) == 2
