from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Message, User
from app.extensions import db
from datetime import datetime

message_bp = Blueprint('message', __name__)


# ---------- 收件箱 ----------
@message_bp.route('/messages')
@login_required
def inbox():
    # 找出所有和当前用户有过对话的人（不重复）
    # 方法：找出所有收件人为自己 或 发件人为自己的消息，按对方ID去重
    from sqlalchemy import or_, desc

    # 查询所有相关消息，按时间倒序
    all_msgs = Message.query.filter(
        or_(Message.receiver_id == current_user.id, Message.sender_id == current_user.id)
    ).order_by(desc(Message.timestamp)).all()

    # 用字典记录每个对话对象的最新消息
    chat_dict = {}
    for msg in all_msgs:
        # 找出对方ID
        other_id = msg.sender_id if msg.receiver_id == current_user.id else msg.receiver_id
        # 如果这个对话还没记录过（由于已经按时间倒序，第一次记录的就是最新的）
        if other_id not in chat_dict:
            other_user = User.query.get(other_id)
            chat_dict[other_id] = {
                'user_id': other_id,
                'username': other_user.username,
                'latest_msg': msg.content[:30]  # 截取前30字
            }

    # 转成列表传给前端
    chat_box_list = list(chat_dict.values())
    return render_template('message/inbox.html', chat_box_list=chat_box_list)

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

        # 发送成功后跳转到聊天页面
        return redirect(url_for('message.chat', user_id=receiver.id))

    # GET 请求：显示发送消息的页面
    return render_template('message/send.html', target_user=receiver, chat_records=[])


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


@message_bp.route('/chat/<int:user_id>')
@login_required
def chat(user_id):
    target_user = User.query.get_or_404(user_id)

    # 查询双方的聊天记录（我发给对方的 + 对方发给我的）
    chat_history = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.timestamp.asc()).all()

    # 转换成前端需要的格式
    chat_records = []
    for msg in chat_history:
        chat_records.append({
            'content': msg.content,
            'send_time': msg.timestamp.strftime('%Y-%m-%d %H:%M'),
            'is_self': (msg.sender_id == current_user.id)
        })

    return render_template('message/send.html', target_user=target_user, chat_records=chat_records)