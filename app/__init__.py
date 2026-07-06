from flask import Flask
from .config import Config
from .extensions import db, migrate


def create_app(config_class=Config):
    # 创建 Flask 实例
    app = Flask(__name__)

    # 加载配置
    app.config.from_object(config_class)

    # 初始化扩展（把 app 注入到 db, migrate, login_manager 中）
    db.init_app(app)
    migrate.init_app(app, db)
    # login_manager.init_app(app)

    # 注册蓝图（先注册 main_bp，后面我们会在 routes.py 里定义它）
    from .routes import main_bp
    app.register_blueprint(main_bp)

    return app