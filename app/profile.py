from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from .extensions import db

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        # 获取表单数据
        nickname = request.form.get('nickname')
        bio = request.form.get('bio')

        # 更新当前用户的数据
        if nickname:
            current_user.nickname = nickname
        current_user.bio = bio

        # 保存到数据库
        db.session.commit()

        # 重定向回个人中心（刷新页面显示新数据）
        return redirect(url_for('profile.profile'))

    # GET 请求：显示个人资料页面
    return render_template('profile.html', user=current_user)