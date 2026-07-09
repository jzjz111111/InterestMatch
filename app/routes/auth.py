from _testcapi import error
from flask import Blueprint, render_template, redirect, url_for, request, session
from flask_login import login_user, logout_user, login_required
from app.models import User
from app.extensions import db

auth_bp = Blueprint('auth', __name__)


# ------------------ 注册（你已经写好了，保持不变） ------------------
@auth_bp.route('/register')
def register():
    return render_template('auth/register.html')


@auth_bp.route('/register', methods=['POST'])
def register_post():
    username = request.form.get('username')
    password = request.form.get('password')
    nickname = request.form.get('nickname', '新用户')
    gender = request.form.get('gender', '')  # 新增
    age = request.form.get('age', 0)  # 新增
    if not username:
        return render_template('auth/register.html', error_msg='用户名不能为空！')
    if not password:
        return render_template('auth/register.html', error_msg='密码不能为空！')

    user = User.query.filter_by(username=username).first()
    if user:
        return render_template('auth/register.html',error_msg='用户名已存在，请重新注册')

    new_user = User(
        username=username,
        nickname=nickname,
        gender=gender,      # 新增
        age=int(age) if age else 0  # 新增
    )
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()
    return redirect(url_for('auth.login'))


# ------------------ 登录（新功能） ------------------
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # 如果用户已经登录，直接跳转到首页（避免重复登录）
    # 这里我们稍后添加 current_user 判断，现在先忽略

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # 1. 根据用户名查数据库
        user = User.query.filter_by(username=username).first()

        # 2. 如果用户存在 且 密码验证通过
        if user and user.check_password(password):
            # 3. 调用 Flask-Login 的方法，记录会话（相当于发了一张“通行证”）
            login_user(user)
            # 4. 跳转到首页（或者个人中心）
            return redirect(url_for('main.index'))
        else:
            # 简单的错误提示（后续可以让前端同学美化）
            return render_template('auth/login.html', error_msg='用户名或密码错误，请重试！')

    # 如果是 GET 请求，就显示登录页面
    return render_template('auth/login.html')


# ------------------ 登出（新功能） ------------------
@auth_bp.route('/logout')
@login_required  # 只有登录了才能登出，防止非法操作
def logout():
    session.pop('match_results', None)  # 清除匹配结果
    logout_user()  # 清除会话
    return render_template('auth/login.html')