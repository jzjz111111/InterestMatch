from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user  # 引入 current_user，它能直接获取当前登录的用户对象

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    # 未登录时直接跳转到登录页面
    if not current_user.is_authenticated:
        #return render_template('auth/login.html')
        return redirect(url_for('auth.login'))
    # 把当前用户对象传给模板
    return render_template('index.html', user=current_user)