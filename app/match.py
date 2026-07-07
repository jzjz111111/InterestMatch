from flask import Blueprint, render_template
from flask_login import login_required, current_user
from .models import User
from .match_engine import get_match_result

match_bp = Blueprint('match', __name__)


@match_bp.route('/match')
@login_required  # 必须登录才能看匹配结果
def show_match():
    # 1. 获取当前登录用户的兴趣描述
    my_bio = current_user.bio if current_user.bio else ""

    # 2. 获取所有其他用户（排除自己）
    other_users = User.query.filter(User.id != current_user.id).all()

    # 3. 将数据库对象转换成 match_engine 需要的字典列表
    #    注意：如果别人的 bio 是空的，引擎会自动忽略
    users_list = [
        {
            'id': user.id,
            'nickname': user.nickname,
            'bio': user.bio if user.bio else ""
        }
        for user in other_users
    ]

    # 4. 调用我们的核心算法
    match_results = get_match_result(my_bio, users_list)

    # 5. 渲染模板，把结果传过去
    return render_template('match.html', results=match_results)