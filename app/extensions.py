from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
#from flask_login import LoginManager

# 创建数据库操作对象
db = SQLAlchemy()

# 创建数据库迁移对象
migrate = Migrate()

# 创建登录管理对象
# login_manager = LoginManager()
# # 设置登录页面的端点（稍后我们会创建这个路由）
# login_manager.login_view = 'main.login'
# login_manager.login_message = '请先登录后再访问此页面。'