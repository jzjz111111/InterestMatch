from app import create_app

app = create_app()
#1.首页
@app.route('/')
def index():
    return render_template("index.html")
# 登录路由
@app.route("/login", methods=["GET", "POST"])
def login():
    return render_template("auth/login.html")

# 注册路由
@app.route("/register", methods=["GET", "POST"])
def register():
    return render_template("auth/register.html")

# 4.个人中心 profile/profile.html
@app.route('/profile', methods=["GET", "POST"])
def profile():
    # 模拟用户数据，页面渲染{{ user.xxx }}
    mock_user = {
        "username": "测试用户",
        "gender": "男",
        "age": "20",
        "interest": ""
    }
    return render_template("profile/profile.html", user=mock_user)

# 5.智能匹配页 match/match.html
@app.route('/match', methods=["GET", "POST"])
def match():
    mock_result = [
        {"username":"小宇", "gender":"男", "age":19, "interest":"篮球动漫", "similar":90}
    ]
    return render_template("match/match.html", match_result=mock_result)

# 6.私信收件箱 message/inbox.html
@app.route('/message')
def message_inbox():
    mock_chat_list = [{"username":"小宇", "last_msg":"你好"}]
    return render_template("message/inbox.html", chat_list=mock_chat_list)

# 7.单人聊天发送页面 message/send.html（带参数对方用户名）
@app.route('/chat/<target_name>', methods=["GET", "POST"])
def chat(target_name):
    target_info = {"username":target_name, "gender":"男", "age":19}
    chat_records = []
    return render_template("message/send.html", target_user=target_info, chat_records=chat_records)
if __name__ == '__main__':
    app.run(debug=True)