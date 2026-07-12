from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    # 未登录跳转登录页
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))

    # 登录成功，初始化资讯数据
    category_list = ["社团招新", "比赛活动", "热点事件"]
    static_tweets = [
        # 社团招新
        {
            "title": "“新”之所向｜看过来！看过来！安网阁协会招新啦！",
            "link": "https://mp.weixin.qq.com/s/_Cz31-xNQKvscC4i7BfOuw",
            "desc": "看了我们协会的介绍 你是否想加入我们？如果是 快来加入我们的招新群吧~",
            "category": "社团招新",
            "cover_img":"tw1.jpg"
        },
        {
            "title": "招新｜三院文艺队伍拍拍你：“萌新，请留步”",
            "link": "https://mp.weixin.qq.com/s/K_NFpNRiFziCytR9XfuZkw",
            "desc": "话剧社招新视频、啦啦操队 核心理念我们的核心理念...",
            "category": "社团招新",
            "cover_img":"tw2.jpg"
        },
        {
            "title": "招新｜三院团委融媒体中心：“媒”你不行",
            "link": "https://mp.weixin.qq.com/s/pOUaILm-p0pNXHE60pc89Q",
            "desc": "全心策划和打造三院中心特色文化...",
            "category": "社团招新",
            "cover_img":"tw3.jpg"
        },
        # 比赛活动
        {
            "title": "2026‘计信杯’篮球比赛报名通知",
            "link": "",
            "desc": "面向全院本科生，研究生开放报名，每支队伍5名首发+3名替补；报名截止5月31日22点，报名表已上传群文件；小组赛、淘汰赛依次进行，想参赛的同学扫码进群获取赛程、分组规则。可扫码加入赛事群聊",
            "category": "比赛活动",
            "cover_img": "bisai1.jpg",
            "no_link": True
        },
        {
            "title": "2026‘计信杯’足球比赛报名通知",
            "link": "",
            "desc": "面向全院本科生，研究生及教职工开放报名，每支队伍5-12人；报名截止5月19日22点，报名表已上传群文件；想参赛的同学扫码进群获取赛程、分组规则。可扫码加入赛事群聊",
            "category": "比赛活动",
            "cover_img": "bisai2.jpg",
            "no_link": True
        },
        {
            "title": "2026‘计信杯’气排联赛报名通知",
            "link": "",
            "desc": "面向全院本科生，研究生及教职工开放报名，每支队伍5-10人，每队至少两名女生；报名截止3月18日12点，报名表已上传群文件；想参赛的同学扫码进群获取赛程、分组规则。可扫码加入赛事群聊",
            "category": "比赛活动",
            "cover_img": "bisai3.jpg",
            "no_link": True
        },
        # 热点事件
        {
            "title": "世界杯前线热点",
            "link": "https://news.qq.com/rain/a/20260710A022IK00?adChannelId=quanyun",
            "desc": "2-0！世界杯首支4强球队出炉：法国杀疯了 欧洲围剿阿根廷",
            "category": "热点事件",
            "cover_img":"zuqiu1.png"

        },
        {
            "title": "女篮激烈复仇战",
            "link": "https://news.qq.com/rain/a/20260709V09SJH00?adChannelId=sports",
            "desc": "中国女篮半场十17分被翻盘，王思雨18分拼尽全力",
            "category": "热点事件",
            "cover_img":"baseketball1.png"
        },
        {
            "title": "41岁C罗洒泪谢幕",
            "link": "https://news.qq.com/rain/a/20260707A01MSA00",
            "desc": "西班牙1-0葡萄牙进8强，梅里诺第91分钟绝杀",
            "category": "热点事件",
            "cover_img": "zuqiu2.png"

        }
    ]
    # 按分类分组推文
    group_data = {}
    for cate in category_list:
        group_data[cate] = [item for item in static_tweets if item["category"] == cate]
    video_list = [
        {
            "title": "摄影拍照手法分享",
            "src": "video1.mp4",
            "desc": "学习了解不同拍摄手法和画面参数"
        },
        {
            "title": "画画教学",
            "src": "video2.mp4",
            "desc": "画人物的脸型奇怪，画画技巧学起来"
        },
        {
            "title": "旅游胜地推荐",
            "src": "video3.mp4",
            "desc": "美丽中国，期待你来探索！"
        },
        {
            "title": "自学剪辑day1",
            "src": "video4.mp4",
            "desc": "跟着博主零基础学剪辑第一天打卡！"
        },
        {
            "title": "《期待爱》翻唱",
            "src": "video5.mp4",
            "desc": "想要找回来，自己的节拍~"
        },
        {
            "title": "一起来拼豆",
            "src": "video6.mp4",
            "desc": "芭乐kitty拼豆图纸分享"
        }
    ]
    # 渲染时传给模板
    # 只返回一次，一次性传全部变量
    return render_template(
        "index.html",
        user=current_user,
        categories=category_list,
        tweet_groups=group_data,
        video_list = video_list

    )