import os


class Config:
    # 会话加密密钥（生产环境要换成随机字符串）
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-123456'

    # 数据库连接地址（使用 SQLite，数据库文件放在 instance/app.db）
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
                              'sqlite:///' + os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'instance',
                                                          'app.db')

    # 关闭追踪修改（减少性能开销）
    SQLALCHEMY_TRACK_MODIFICATIONS = False