from flask import Blueprint, render_template

# 创建一个蓝图对象，名字叫 main
main_bp = Blueprint('main', __name__)

# 首页路由：访问 http://127.0.0.1:5000 时触发
@main_bp.route('/')
def index():
    # 渲染 templates 文件夹下的 index.html 模板
    return render_template('index.html')