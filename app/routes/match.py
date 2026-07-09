from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from app.models import User
from app.extensions import db  # 新增导入db
from app.match_engine import get_match_result

match_bp = Blueprint('match', __name__)


@match_bp.route('/match', methods=['GET', 'POST'])
@login_required
def show_match():
    # 处理POST请求（可能是保存兴趣，也可能是点击匹配按钮）
    if request.method == 'POST':
        bio = request.form.get('bio', '').strip()
        # 更新当前用户的兴趣
        current_user.bio = bio
        db.session.commit()
        # 然后继续往下执行匹配（用刚保存的bio）
        # 注意：不能用my_bio=current_user.bio，因为current_user对象已经更新，但可能还没刷新
        my_bio = bio  # 直接用刚获取的bio
    else:
        # GET请求：从数据库获取
        my_bio = current_user.bio or ""

    # 如果用户没有兴趣，直接提示
    if not my_bio or len(my_bio.strip()) == 0:
        return render_template('match.html', no_bio=True)

    # 获取所有其他用户
    other_users = User.query.filter(User.id != current_user.id).all()
    users_list = [
        {'id': user.id, 'nickname': user.nickname, 'bio': user.bio or ""}
        for user in other_users
    ]

    # 执行匹配计算
    match_results = get_match_result(my_bio, users_list)

    # 没有匹配结果
    if not match_results:
        return render_template('match.html', no_match=True)
    match_results = [item for item in match_results if item['score'] > 0]

    # 正常返回结果
    return render_template('match.html', results=match_results)