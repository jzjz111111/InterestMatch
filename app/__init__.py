from flask import Flask
from .config import Config
from .extensions import db, migrate,login_manager


def create_app(config_class=Config):
    # 创建 Flask 实例
    app = Flask(__name__)

    # 加载配置
    app.config.from_object(config_class)

    # 初始化扩展（把 app 注入到 db, migrate, login_manager 中）
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # 注册蓝图（先注册 main_bp，后面我们会在 main.py 里定义它）
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.match import match_bp
    from app.routes.profile import profile_bp
    from app.routes.message import message_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp,url_prefix='/auth')
    app.register_blueprint(match_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(message_bp)

    return app