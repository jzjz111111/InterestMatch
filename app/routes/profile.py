from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Message

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        nickname = request.form.get('nickname', '').strip()
        gender = request.form.get('gender')
        age = request.form.get('age', 0)

        if not nickname:
            return render_profile_page(current_user, error='昵称不能为空！')

        if age:
            try:
                age = int(age)
                if age < 12 or age > 100:
                    return render_profile_page(current_user, error='年龄必须在12-100岁之间！')
                current_user.age = age
            except ValueError:
                return render_profile_page(current_user, error='年龄必须是数字！')

        current_user.nickname = nickname
        current_user.gender = gender
        db.session.commit()

        return render_profile_page(current_user, msg='✅ 资料保存成功！')

    return render_profile_page(current_user)


def render_profile_page(user, msg=None, error=None):
    # 社交统计（保留）
    all_msgs = Message.query.filter(
        (Message.sender_id == user.id) | (Message.receiver_id == user.id)
    ).all()
    matched_user_ids = set()
    for msg in all_msgs:
        if msg.sender_id == user.id:
            matched_user_ids.add(msg.receiver_id)
        else:
            matched_user_ids.add(msg.sender_id)
    match_count = len(matched_user_ids)

    received_count = Message.query.filter_by(receiver_id=user.id).count()
    sent_count = Message.query.filter_by(sender_id=user.id).count()

    return render_template(
        'profile.html',
        user=user,
        match_count=match_count,
        received_count=received_count,
        sent_count=sent_count,
        msg=msg,
        error=error
    )