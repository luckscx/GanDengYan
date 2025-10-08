"""
AI策略模块
包含各种游戏策略实现
"""

from .base import BaseStrategy
from .first_play import FirstPlayStrategy
from .follow_play import FollowPlayStrategy

__all__ = [
    'BaseStrategy',
    'FirstPlayStrategy', 
    'FollowPlayStrategy'
]
