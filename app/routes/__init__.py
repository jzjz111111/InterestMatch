from .main import main_bp
from .auth import auth_bp
from .match import match_bp
from .profile import profile_bp
from .message import message_bp

# 导出所有蓝图，供外部使用
__all__ = ['main_bp', 'auth_bp', 'match_bp', 'profile_bp', 'message_bp']