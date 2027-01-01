"""The 22 stable achievement definitions from docs/achievements."""

# code, Chinese name, English name, emoji, rarity, scope, description
DEFINITIONS = (
    ("first_steps", "第一步", "First Steps", "🌱", "Common", "global", "首次答对题目"),
    ("getting_started", "渐入佳境", "Getting Started", "📖", "Common", "global", "答对 10 道不同题目"),
    ("dedicated_learner", "专注学习", "Dedicated Learner", "🎯", "Rare", "global", "答对 50 道不同题目"),
    ("century", "百题斩", "Century", "💯", "Epic", "global", "答对 100 道不同题目"),
    ("conqueror", "题海征服者", "Conqueror", "🏅", "Legendary", "global", "答对 200 道不同题目"),
    ("three_day_promise", "三日之约", "Three-Day Promise", "🔥", "Common", "global", "连续 3 天正式提交"),
    ("explorer", "探索者", "Explorer", "🧭", "Rare", "global", "在至少 3 门课程中答对题目"),
    ("all_rounder", "全能选手", "All-Rounder", "🌈", "Epic", "global", "答对全部四种难度的题目"),
    ("course_welcome", "初入课堂", "Welcome Aboard", "🎓", "Common", "course", "首次答对本课程题目"),
    ("course_explorer", "课程探索者", "Course Explorer", "📚", "Common", "course", "答对本课程 20 道不同题目"),
    ("topic_master", "知识通晓", "Topic Master", "🧠", "Epic", "course", "答对一个正式主题的全部题目"),
    ("course_graduate", "课程毕业生", "Graduate", "🏆", "Legendary", "course", "答对本课程全部正式题目"),
    ("challenge_accepted", "迎难而上", "Challenge Accepted", "🧗", "Rare", "course", "首次答对本课程 Hard 题目"),
    ("boss_slayer", "王者降临", "Boss Slayer", "👑", "Epic", "course", "首次答对本课程 Ultra 题目"),
    ("no_more_gaps", "查漏补缺", "No More Gaps", "🔍", "Epic", "course", "答对所有曾答错的本课程题目"),
    ("perfect_course", "完美通关", "Perfect Course", "💎", "Legendary", "course", "本课程全部题目首次提交均正确"),
    ("night_owl", "夜猫子", "Night Owl", "🦉", "Secret", "global", "本地时间 00:00–04:59 答对题目"),
    ("early_bird", "晨间学者", "Early Bird", "🌅", "Secret", "global", "本地时间 05:00–07:00 答对题目"),
    ("comeback_kid", "逆风翻盘", "Comeback Kid", "🍀", "Secret", "global", "同一题至少三次答错后答对"),
    ("ice_cold", "冷静大师", "Ice Cold", "🧊", "Secret", "global", "连续 10 道不同题首次提交正确"),
    ("welcome_back", "老友归来", "Welcome Back", "🕰️", "Secret", "global", "至少 30 个无活动日后答对题目"),
    ("lucky_discovery", "意外惊喜", "Lucky Discovery", "🎲", "Secret", "global", "全局首次答对 Ultra 题目"),
)

BY_CODE = {definition[0]: definition for definition in DEFINITIONS}
