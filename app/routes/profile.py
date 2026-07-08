from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from app.extensions import db

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        # 获取所有表单数据
        nickname = request.form.get('nickname', '').strip()
        age = request.form.get('age', 0)
        bio = request.form.get('bio', '').strip()

        # 验证昵称不能为空
        if not nickname:
            return render_template('profile.html', user=current_user, error='昵称不能为空！')

        # 验证年龄（如果有填）
        if age:
            try:
                age = int(age)
                if age < 12 or age > 100:
                    return render_template('profile.html', user=current_user, error='年龄必须在12-100岁之间！')
                current_user.age = age
            except ValueError:
                return render_template('profile.html', user=current_user, error='年龄必须是数字！')

        # 更新所有字段
        current_user.nickname = nickname
        current_user.bio = bio
        db.session.commit()

        return render_template('profile.html', user=current_user, msg='✅ 资料保存成功！')

    return render_template('profile.html', user=current_user)