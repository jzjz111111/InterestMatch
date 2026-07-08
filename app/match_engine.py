import jieba
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------- 停用词表（为了精确，去掉了“不”、“没”、“无”） ----------
STOPWORDS = set([
    '我', '你', '他', '她', '它', '我们', '你们', '他们', '她们',
    '的', '了', '在', '是', '也', '就', '都', '说', '要', '想',
    '很', '太', '非常', '特别', '十分', '更', '最',
    '喜欢', '爱', '看', '听', '玩', '吃', '喝', '做', '去', '来',
    '和', '与', '或', '但', '而', '因为', '所以', '如果', '虽然',
    '这', '那', '其', '它', '他', '她', '什么', '怎么', '怎样',
    # 注意：这里不包含 '不', '没', '无'
])

# ---------- 定义否定词集合 ----------
NEGATION_WORDS = {'不', '没', '无'}


def preprocess_text(text):
    """
    核心修复：否定词穿透停用词，直接污染实词。
    输入: "我不喜欢打篮球"
    分词结果: ['我', '不', '喜欢', '打篮球']
    处理过程: 遇到 '不' -> 标记 negate=True -> 跳过 '喜欢'(停用词) -> 遇到 '打篮球' -> 添加 'NOT_打篮球'
    输出: "NOT_打篮球"
    """
    # 1. 清洗特殊符号
    text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', ' ', text)

    # 2. 结巴分词
    raw_words = jieba.lcut(text)
    raw_words = [w for w in raw_words if w.strip()]  # 去除空字符串

    # 3. 状态机处理
    filtered_words = []
    negate = False  # 否定标记

    for word in raw_words:
        # 情况 A：遇到否定词，打开标记（不急着添加，等后面的实词）
        if word in NEGATION_WORDS:
            negate = True
            continue

        # 情况 B：遇到停用词或单字（长度<=1）
        # 特别注意：如果是否定状态，不要重置，让否定“穿透”这些词，直到遇见实词
        if word in STOPWORDS or len(word) <= 1:
            continue

        # 情况 C：遇到了真正的实词（关键词）
        if negate:
            # 给实词加上 NOT_ 前缀，然后重置否定标记
            filtered_words.append(f"NOT_{word}")
            negate = False
        else:
            filtered_words.append(word)

    # 如果最后否定标记没消耗掉（比如只写了“我不”），直接忽略它
    return ' '.join(filtered_words)


def get_match_result(my_bio, all_users):
    if my_bio is None:
        my_bio = ""
    if not my_bio or len(my_bio.strip()) == 0:
        return []

    user_bios = [my_bio] + [user['bio'] for user in all_users if user['bio']]
    if len(user_bios) <= 1:
        return []

    processed_texts = [preprocess_text(text) for text in user_bios]

    # 开启 N-Gram (1,2) 捕捉“打篮球”这种双词组合，提高精度
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(processed_texts)
    similarity_scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix).flatten()
    feature_names = vectorizer.get_feature_names_out()

    results = []
    for idx, user in enumerate([{'id': 0, 'nickname': '我自己'}] + all_users):
        if idx == 0:
            continue
        if not user.get('bio'):
            continue

        score = similarity_scores[idx]

        # 提取共同关键词
        my_vector = tfidf_matrix[0].toarray().flatten()
        other_vector = tfidf_matrix[idx].toarray().flatten()

        common_words = []
        for i, (v1, v2) in enumerate(zip(my_vector, other_vector)):
            if v1 > 0 and v2 > 0:
                # 过滤掉长度<=1的无意义词
                if len(feature_names[i]) > 1:
                    common_words.append(feature_names[i])

        results.append({
            'user_id': user['id'],
            'nickname': user['nickname'],
            'score': round(float(score), 4),
            'common_keywords': common_words[:3],  # 取前3个
            'bio': user['bio']
        })

    results.sort(key=lambda x: x['score'], reverse=True)
    return results