from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.models import Message, User
from app.extensions import db
from datetime import datetime

message_bp = Blueprint('message', __name__)


# ---------- 收件箱 ----------
@message_bp.route('/messages')
@login_required
def inbox():
    from sqlalchemy import or_, desc

    # ---------- 1. 获取左侧联系人列表（和原来一样） ----------
    all_msgs = Message.query.filter(
        or_(Message.receiver_id == current_user.id, Message.sender_id == current_user.id)
    ).order_by(desc(Message.timestamp)).all()

    chat_dict = {}
    for msg in all_msgs:
        other_id = msg.sender_id if msg.receiver_id == current_user.id else msg.receiver_id
        if other_id not in chat_dict:
            other_user = User.query.get(other_id)
            # 这里前端需要 nickname，已经改好了
            chat_dict[other_id] = {
                'user_id': other_id,
                'nickname': other_user.nickname,
                'latest_msg': msg.content[:30]
            }
    chat_box_list = list(chat_dict.values())

    # ---------- 2. 获取右侧聊天数据（根据 URL 参数 ?user_id=xxx） ----------
    target_user = None
    chat_records = []

    user_id = request.args.get('user_id', type=int)  # 从 URL 中取 user_id

    # 如果有 user_id 参数，并且这个用户存在，就查聊天记录
    if user_id:
        target_user = User.query.get(user_id)
        if target_user:
            chat_history = Message.query.filter(
                ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
                ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
            ).order_by(Message.timestamp.asc()).all()

            for msg in chat_history:
                chat_records.append({
                    'content': msg.content,
                    'send_time': msg.timestamp.strftime('%Y-%m-%d %H:%M'),
                    'is_self': (msg.sender_id == current_user.id)
                })
        else:
            # 如果传的 user_id 无效，就清空，让页面显示“请选择聊天”
            target_user = None

    # ---------- 3. 渲染同一个页面 ----------
    return render_template(
        'message/inbox.html',
        chat_box_list=chat_box_list,
        target_user=target_user,
        chat_records=chat_records
    )
# ---------- 发送消息页面（GET） + 处理发送（POST） ----------
@message_bp.route('/messages/send/<int:user_id>', methods=['GET', 'POST'])
@login_required
def send_message(user_id):
    receiver = User.query.get_or_404(user_id)

    # ===== 处理 POST（发送消息） =====
    if request.method == 'POST':
        content = request.form.get('content')
        if not content or len(content.strip()) == 0:
            # return "消息内容不能为空！", 400
            return redirect(url_for('message.inbox',error_msg="消息不能为空"))
        new_msg = Message(
            sender_id=current_user.id,
            receiver_id=receiver.id,
            content=content.strip()
        )
        db.session.add(new_msg)
        db.session.commit()

        # POST 完成后，继续往下执行，查询历史记录并渲染页面

    # ===== GET 和 POST 都会执行到这里：查询历史记录 =====
    chat_history = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.timestamp.asc()).all()

    chat_records = []
    for msg in chat_history:
        chat_records.append({
            'content': msg.content,
            'send_time': msg.timestamp.strftime('%Y-%m-%d %H:%M'),
            'is_self': (msg.sender_id == current_user.id)
        })

    return render_template(
        'message/send.html',
        target_user=receiver,
        chat_records=chat_records,
        from_page='match'  # 告诉前端“来自匹配页”
    )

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
    # 获取来源参数，默认为inbox
    from_page = request.args.get('_from', 'inbox')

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

    return render_template('message/send.html', target_user=target_user, chat_records=chat_records, from_page=from_page)


# ---------- AJAX发送消息API ----------
@message_bp.route('/messages/send_ajax/<int:user_id>', methods=['POST'])
@login_required
def send_message_ajax(user_id):
    receiver = User.query.get_or_404(user_id)
    content = request.form.get('content')
    
    if not content or len(content.strip()) == 0:
        return jsonify({'success': False, 'error': '消息内容不能为空'}), 400
    
    new_msg = Message(
        sender_id=current_user.id,
        receiver_id=receiver.id,
        content=content.strip()
    )
    db.session.add(new_msg)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': {
            'content': new_msg.content,
            'send_time': new_msg.timestamp.strftime('%Y-%m-%d %H:%M'),
            'is_self': True
        }
    })


# ---------- AJAX获取聊天记录API ----------
@message_bp.route('/messages/get_chat/<int:user_id>')
@login_required
def get_chat_ajax(user_id):
    target_user = User.query.get_or_404(user_id)
    
    chat_history = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.timestamp.asc()).all()
    
    chat_records = []
    for msg in chat_history:
        chat_records.append({
            'content': msg.content,
            'send_time': msg.timestamp.strftime('%Y-%m-%d %H:%M'),
            'is_self': (msg.sender_id == current_user.id)
        })
    
    return jsonify({'success': True, 'chat_records': chat_records})