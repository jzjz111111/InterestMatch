from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from app.models import User
from app.match_engine import get_match_result

match_bp = Blueprint('match', __name__)


@match_bp.route('/match', methods=['GET', 'POST'])
@login_required
def show_match():
    # 新增：GET 请求只显示页面，不执行匹配
    if request.method == 'GET':
        return render_template('match.html')
    my_bio = current_user.bio or ""

    # 情况1：用户没填兴趣
    if not my_bio or len(my_bio.strip()) == 0:
        return render_template('match.html', no_bio=True)

    # GET请求：只显示页面，不执行匹配
    if request.method == 'GET':
        return render_template('match.html')

    # POST请求：执行匹配计算
    # 获取其他用户
    other_users = User.query.filter(User.id != current_user.id).all()
    users_list = [
        {'id': user.id, 'nickname': user.nickname, 'bio': user.bio or ""}
        for user in other_users
    ]

    match_results = get_match_result(my_bio, users_list)

    # 情况2：没有匹配结果
    if not match_results:
        return render_template('match.html', no_match=True)

    # 正常返回结果
    return render_template('match.html', results=match_results)