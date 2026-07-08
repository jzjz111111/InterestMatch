from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from app.extensions import db

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        nickname = request.form.get('nickname')
        bio = request.form.get('bio')  # 注意这里是 bio，不是 interest

        if nickname:
            current_user.nickname = nickname
        current_user.bio = bio
        db.session.commit()

        # 传成功消息给模板
        return render_template('profile.html', user=current_user, msg='资料保存成功！')

    return render_template('profile.html', user=current_user)