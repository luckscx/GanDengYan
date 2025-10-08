"""
游戏状态持久化系统
"""

from __future__ import annotations

import json
import pickle
import os
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path

from .game_state import GameState, Player, GameHistory, PlayerAction
from .card import Card, CardCombination, CardType, Rank, Suit
from .win_condition import WinConditionChecker, WinInfo


class GamePersistence:
    """游戏状态持久化管理器"""
    
    def __init__(self, save_directory: str = "saves"):
        self.save_directory = Path(save_directory)
        self.save_directory.mkdir(exist_ok=True)
        
        # 支持的保存格式
        self.supported_formats = {
            "json": self._save_json,
            "pickle": self._save_pickle
        }
        
        self.supported_load_formats = {
            "json": self._load_json,
            "pickle": self._load_pickle
        }
    
    def save_game(self, game_state: GameState, filename: str, format: str = "json") -> bool:
        """保存游戏状态"""
        if format not in self.supported_formats:
            raise ValueError(f"不支持的保存格式: {format}")
        
        try:
            save_path = self.save_directory / f"{filename}.{format}"
            self.supported_formats[format](game_state, save_path)
            
            # 保存元数据
            self._save_metadata(filename, format, save_path)
            
            print(f"游戏状态已保存到: {save_path}")
            return True
        except Exception as e:
            print(f"保存游戏状态失败: {e}")
            return False
    
    def load_game(self, filename: str, format: str = "json") -> Optional[GameState]:
        """加载游戏状态"""
        if format not in self.supported_load_formats:
            raise ValueError(f"不支持的加载格式: {format}")
        
        try:
            save_path = self.save_directory / f"{filename}.{format}"
            if not save_path.exists():
                print(f"保存文件不存在: {save_path}")
                return None
            
            game_state = self.supported_load_formats[format](save_path)
            
            # 验证加载的游戏状态
            if self._validate_game_state(game_state):
                print(f"游戏状态已从 {save_path} 加载")
                return game_state
            else:
                print("加载的游戏状态无效")
                return None
        except Exception as e:
            print(f"加载游戏状态失败: {e}")
            return None
    
    def list_saves(self) -> List[Dict[str, Any]]:
        """列出所有保存的游戏"""
        saves = []
        
        for file_path in self.save_directory.glob("*"):
            if file_path.is_file():
                metadata = self._load_metadata(file_path.stem)
                if metadata:
                    saves.append({
                        "filename": file_path.stem,
                        "format": file_path.suffix[1:],
                        "path": str(file_path),
                        "metadata": metadata
                    })
        
        # 按保存时间排序
        saves.sort(key=lambda x: x["metadata"].get("timestamp", 0), reverse=True)
        return saves
    
    def delete_save(self, filename: str, format: str = "json") -> bool:
        """删除保存的游戏"""
        try:
            save_path = self.save_directory / f"{filename}.{format}"
            if save_path.exists():
                save_path.unlink()
                
                # 删除元数据文件
                metadata_path = self.save_directory / f"{filename}.meta"
                if metadata_path.exists():
                    metadata_path.unlink()
                
                print(f"已删除保存文件: {save_path}")
                return True
            else:
                print(f"保存文件不存在: {save_path}")
                return False
        except Exception as e:
            print(f"删除保存文件失败: {e}")
            return False
    
    def _save_json(self, game_state: GameState, file_path: Path) -> None:
        """以JSON格式保存游戏状态"""
        state_data = self._serialize_game_state(game_state)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(state_data, f, ensure_ascii=False, indent=2)
    
    def _load_json(self, file_path: Path) -> GameState:
        """从JSON格式加载游戏状态"""
        with open(file_path, 'r', encoding='utf-8') as f:
            state_data = json.load(f)
        
        return self._deserialize_game_state(state_data)
    
    def _save_pickle(self, game_state: GameState, file_path: Path) -> None:
        """以Pickle格式保存游戏状态"""
        with open(file_path, 'wb') as f:
            pickle.dump(game_state, f)
    
    def _load_pickle(self, file_path: Path) -> GameState:
        """从Pickle格式加载游戏状态"""
        with open(file_path, 'rb') as f:
            return pickle.load(f)
    
    def _serialize_game_state(self, game_state: GameState) -> Dict[str, Any]:
        """序列化游戏状态"""
        # 序列化玩家
        players_data = []
        for player in game_state.players:
            player_data = {
                "player_id": player.player_id,
                "name": player.name,
                "hand": [self._serialize_card(card) for card in player.hand],
                "is_dealer": player.is_dealer,
                "is_active": player.is_active
            }
            players_data.append(player_data)
        
        # 序列化牌堆
        deck_data = [self._serialize_card(card) for card in game_state.deck]
        
        # 序列化弃牌堆
        discard_pile_data = [self._serialize_card(card) for card in game_state.discard_pile]
        
        # 序列化最后出牌
        last_play_data = None
        if game_state.last_play:
            last_play_data = {
                "cards": [self._serialize_card(card) for card in game_state.last_play.cards],
                "card_type": game_state.last_play.card_type.value,
                "rank_value": game_state.last_play.rank_value
            }
        
        # 序列化历史记录
        history_data = []
        for history in game_state.history:
            history_item = {
                "round_number": history.round_number,
                "player_id": history.player_id,
                "action": history.action.value,
                "cards_played": [self._serialize_card(card) for card in history.cards_played] if history.cards_played else None,
                "cards_drawn": [self._serialize_card(card) for card in history.cards_drawn] if history.cards_drawn else None
            }
            if history.card_combination:
                history_item["card_combination"] = {
                    "cards": [self._serialize_card(card) for card in history.card_combination.cards],
                    "card_type": history.card_combination.card_type.value,
                    "rank_value": history.card_combination.rank_value
                }
            history_data.append(history_item)
        
        return {
            "version": "1.0",
            "timestamp": datetime.now().isoformat(),
            "players": players_data,
            "deck": deck_data,
            "discard_pile": discard_pile_data,
            "current_player_index": game_state.current_player_index,
            "last_play": last_play_data,
            "phase": game_state.phase.value,
            "round_number": game_state.round_number,
            "history": history_data,
            "winner": {
                "player_id": game_state.winner.player_id,
                "name": game_state.winner.name
            } if game_state.winner else None
        }
    
    def _deserialize_game_state(self, state_data: Dict[str, Any]) -> GameState:
        """反序列化游戏状态"""
        # 重新创建游戏状态
        game_state = GameState()
        
        # 恢复玩家
        for player_data in state_data["players"]:
            player = Player(
                player_id=player_data["player_id"],
                name=player_data["name"],
                is_dealer=player_data["is_dealer"],
                is_active=player_data["is_active"]
            )
            player.hand = [self._deserialize_card(card_data) for card_data in player_data["hand"]]
            game_state.players.append(player)
        
        # 恢复牌堆
        game_state.deck = [self._deserialize_card(card_data) for card_data in state_data["deck"]]
        
        # 恢复弃牌堆
        game_state.discard_pile = [self._deserialize_card(card_data) for card_data in state_data["discard_pile"]]
        
        # 恢复其他状态
        game_state.current_player_index = state_data["current_player_index"]
        game_state.phase = game_state.phase.__class__(state_data["phase"])
        game_state.round_number = state_data["round_number"]
        
        # 恢复最后出牌
        if state_data["last_play"]:
            last_play_data = state_data["last_play"]
            cards = [self._deserialize_card(card_data) for card_data in last_play_data["cards"]]
            card_type = CardType(last_play_data["card_type"])
            rank_value = last_play_data["rank_value"]
            game_state.last_play = CardCombination(cards, card_type, rank_value)
        
        # 恢复历史记录
        for history_data in state_data["history"]:
            history = GameHistory(
                round_number=history_data["round_number"],
                player_id=history_data["player_id"],
                action=PlayerAction(history_data["action"])
            )
            if history_data["cards_played"]:
                history.cards_played = [self._deserialize_card(card_data) for card_data in history_data["cards_played"]]
            if history_data["cards_drawn"]:
                history.cards_drawn = [self._deserialize_card(card_data) for card_data in history_data["cards_drawn"]]
            if "card_combination" in history_data:
                combo_data = history_data["card_combination"]
                cards = [self._deserialize_card(card_data) for card_data in combo_data["cards"]]
                card_type = CardType(combo_data["card_type"])
                rank_value = combo_data["rank_value"]
                history.card_combination = CardCombination(cards, card_type, rank_value)
            game_state.history.append(history)
        
        # 恢复获胜者
        if state_data["winner"]:
            winner_data = state_data["winner"]
            game_state.winner = next(
                (p for p in game_state.players if p.player_id == winner_data["player_id"]), None
            )
        
        return game_state
    
    def _serialize_card(self, card: Card) -> Dict[str, Any]:
        """序列化单张牌"""
        return {
            "rank": card.rank.name,
            "suit": card.suit.name if card.suit else None
        }
    
    def _deserialize_card(self, card_data: Dict[str, Any]) -> Card:
        """反序列化单张牌"""
        rank = Rank[card_data["rank"]]
        suit = Suit[card_data["suit"]] if card_data["suit"] else None
        return Card(rank, suit)
    
    def _save_metadata(self, filename: str, format: str, file_path: Path) -> None:
        """保存元数据"""
        metadata = {
            "filename": filename,
            "format": format,
            "timestamp": datetime.now().isoformat(),
            "file_size": file_path.stat().st_size,
            "version": "1.0"
        }
        
        metadata_path = self.save_directory / f"{filename}.meta"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
    
    def _load_metadata(self, filename: str) -> Optional[Dict[str, Any]]:
        """加载元数据"""
        metadata_path = self.save_directory / f"{filename}.meta"
        if not metadata_path.exists():
            return None
        
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return None
    
    def _validate_game_state(self, game_state: GameState) -> bool:
        """验证游戏状态的有效性"""
        try:
            # 检查基本属性
            if not hasattr(game_state, 'players') or not game_state.players:
                return False
            
            if not hasattr(game_state, 'deck'):
                return False
            
            # 检查玩家数量
            if len(game_state.players) < 2 or len(game_state.players) > 6:
                return False
            
            # 检查当前玩家索引
            if game_state.current_player_index < 0 or game_state.current_player_index >= len(game_state.players):
                return False
            
            # 检查牌的总数
            total_cards = len(game_state.deck) + len(game_state.discard_pile)
            for player in game_state.players:
                total_cards += len(player.hand)
            
            if total_cards != 54:  # 标准牌堆应该有54张牌
                return False
            
            return True
        except Exception:
            return False
    
    def export_game_data(self, game_state: GameState, filename: str) -> bool:
        """导出游戏数据为可读格式"""
        try:
            export_path = self.save_directory / f"{filename}_export.txt"
            
            with open(export_path, 'w', encoding='utf-8') as f:
                f.write("=== 干瞪眼游戏数据导出 ===\n\n")
                f.write(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"游戏阶段: {game_state.phase.value}\n")
                f.write(f"当前轮次: {game_state.round_number}\n")
                f.write(f"当前玩家: {game_state.get_current_player().name}\n\n")
                
                # 玩家信息
                f.write("=== 玩家信息 ===\n")
                for player in game_state.players:
                    dealer_mark = " (庄家)" if player.is_dealer else ""
                    f.write(f"{player.name}{dealer_mark}: {len(player.hand)}张牌\n")
                    if player.hand:
                        hand_str = " ".join(str(card) for card in player.hand)
                        f.write(f"  手牌: {hand_str}\n")
                f.write("\n")
                
                # 游戏状态
                f.write("=== 游戏状态 ===\n")
                f.write(f"剩余牌数: {len(game_state.deck)}\n")
                f.write(f"弃牌堆: {len(game_state.discard_pile)}张牌\n")
                if game_state.last_play:
                    f.write(f"最后出牌: {game_state.last_play}\n")
                f.write("\n")
                
                # 历史记录
                f.write("=== 游戏历史 ===\n")
                for history in game_state.history[-10:]:  # 只显示最近10条记录
                    f.write(f"{history}\n")
            
            print(f"游戏数据已导出到: {export_path}")
            return True
        except Exception as e:
            print(f"导出游戏数据失败: {e}")
            return False
