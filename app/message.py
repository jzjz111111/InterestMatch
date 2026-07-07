from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from .models import Message, User
from .extensions import db
from datetime import datetime

message_bp = Blueprint('message', __name__)


# ---------- 收件箱 ----------
@message_bp.route('/messages')
@login_required
def inbox():
    # 查询所有发给当前用户的消息，按时间倒序（最新的在前）
    messages = Message.query.filter_by(receiver_id=current_user.id) \
        .order_by(Message.timestamp.desc()).all()
    return render_template('message/inbox.html', messages=messages)


# ---------- 发送消息页面（GET） + 处理发送（POST） ----------
@message_bp.route('/messages/send/<int:user_id>', methods=['GET', 'POST'])
@login_required
def send_message(user_id):
    # 获取收件人信息
    receiver = User.query.get_or_404(user_id)

    # 不能给自己发消息
    if receiver.id == current_user.id:
        return "不能给自己发消息！", 400

    if request.method == 'POST':
        content = request.form.get('content')
        if not content or len(content.strip()) == 0:
            return "消息内容不能为空！", 400

        # 创建新消息
        new_msg = Message(
            sender_id=current_user.id,
            receiver_id=receiver.id,
            content=content.strip()
        )
        db.session.add(new_msg)
        db.session.commit()

        # 发送成功，跳回收件箱
        return redirect(url_for('message.inbox'))

    # GET 请求：显示发送消息的页面
    return render_template('message/send.html', receiver=receiver)


# ---------- 查看消息详情（并自动标记为已读） ----------
@message_bp.route('/messages/detail/<int:msg_id>')
@login_required
def detail(msg_id):
    msg = Message.query.get_or_404(msg_id)

    # 安全校验：只有收件人才能看（发件人也能看，但这里为了隐私，只允许收件人查看并标记已读）
    # 如果是收件人且未读，标记为已读
    if msg.receiver_id == current_user.id and not msg.is_read:
        msg.is_read = True
        db.session.commit()

    # 如果既不是收件人也不是发件人，拒绝访问
    if msg.receiver_id != current_user.id and msg.sender_id != current_user.id:
        return "无权查看此消息", 403

    return render_template('message/detail.html', msg=msg)