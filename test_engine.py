from app.match_engine import get_match_result

my_bio = "我喜欢打篮球"
other_users = [
    {'id': 1, 'nickname': '同好', 'bio': '我非常喜欢打篮球'},
    {'id': 2, 'nickname': '异类', 'bio': '我不喜欢打篮球，觉得很吵'},
]

results = get_match_result(my_bio, other_users)
for item in results:
    print(f"{item['nickname']} | 契合度: {item['score']:.2%} | 共同特征: {item['common_keywords']}")