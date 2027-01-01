# Achievement Catalog — Official Definitions

## 1. General Rules

The initial system contains exactly 22 achievements.

Categories:

- Global: 8
- Course-specific: 8
- Hidden: 6

Each achievement has:

- Stable unique code.
- Chinese name.
- English name.
- Description.
- Official emoji.
- Rarity.
- Scope.
- Unlock condition.

Emoji icons are the official initial badge artwork. Do not generate separate image assets unless explicitly requested.

## 2. Global Achievements

Global progress accumulates across all courses. Each achievement is unlocked once per user.

| Code              | Chinese Name | English Name      | Emoji | Rarity    | Condition                                                                |
| ----------------- | ------------ | ----------------- | ----- | --------- | ------------------------------------------------------------------------ |
| first_steps       | 第一步       | First Steps       | 🌱     | Common    | First successful answer.                                                 |
| getting_started   | 渐入佳境     | Getting Started   | 📖     | Common    | Successfully answer 10 distinct questions.                               |
| dedicated_learner | 专注学习     | Dedicated Learner | 🎯     | Rare      | Successfully answer 50 distinct questions.                               |
| century           | 百题斩       | Century           | 💯     | Epic      | Successfully answer 100 distinct questions.                              |
| conqueror         | 题海征服者   | Conqueror         | 🏅     | Legendary | Successfully answer 200 distinct questions.                              |
| three_day_promise | 三日之约     | Three-Day Promise | 🔥     | Common    | Valid learning activity on 3 consecutive calendar days.                  |
| explorer          | 探索者       | Explorer          | 🧭     | Rare      | Successfully answer questions in at least 3 different courses.           |
| all_rounder       | 全能选手     | All-Rounder       | 🌈     | Epic      | Successfully answer at least one Easy, Medium, Hard, and Ultra question. |

Rules:

- Count distinct question IDs.
- Repeated submissions do not increase distinct-question counts.
- Difficulty comes from the actual question definition.
- Course-specific activity contributes to global progress.

## 3. Course-Specific Achievements

Each course has an independent achievement state.

| Code               | Chinese Name | English Name       | Emoji | Rarity    | Condition                                                                         |
| ------------------ | ------------ | ------------------ | ----- | --------- | --------------------------------------------------------------------------------- |
| course_welcome     | 初入课堂     | Welcome Aboard     | 🎓     | Common    | First successful answer in the course.                                            |
| course_explorer    | 课程探索者   | Course Explorer    | 📚     | Common    | Successfully answer 20 distinct questions in the course.                          |
| topic_master       | 知识通晓     | Topic Master       | 🧠     | Epic      | Successfully answer all published questions in one topic.                         |
| course_graduate    | 课程毕业生   | Graduate           | 🏆     | Legendary | Successfully answer every published question in the course.                       |
| challenge_accepted | 迎难而上     | Challenge Accepted | 🧗     | Rare      | First successful answer to a Hard question in the course.                         |
| boss_slayer        | 王者降临     | Boss Slayer        | 👑     | Epic      | First successful answer to an Ultra question in the course.                       |
| no_more_gaps       | 查漏补缺     | No More Gaps       | 🔍     | Epic      | Successfully answer every question previously answered incorrectly in the course. |
| perfect_course     | 完美通关     | Perfect Course     | 💎     | Legendary | Correctly answer every eligible course question on its first submission.          |

Rules:

- Course achievements are independent.
- Topic evaluation uses existing topic relationships.
- Only published eligible questions are considered.
- New questions published after an achievement is earned do not revoke that achievement.

## 4. Hidden Achievements

Hidden achievements are automatically checked but concealed from the user until unlocked.

| Code            | Chinese Name | English Name    | Emoji | Rarity | Condition                                                                                                               |
| --------------- | ------------ | --------------- | ----- | ------ | ----------------------------------------------------------------------------------------------------------------------- |
| night_owl       | 夜猫子       | Night Owl       | 🦉     | Secret | Successfully answer between 00:00 and 04:59 local time.                                                                 |
| early_bird      | 晨间学者     | Early Bird      | 🌅     | Secret | Successfully answer between 05:00 and 07:00 local time.                                                                 |
| comeback_kid    | 逆风翻盘     | Comeback Kid    | 🍀     | Secret | Incorrectly answer the same question at least 3 times before eventually succeeding.                                     |
| ice_cold        | 冷静大师     | Ice Cold        | 🧊     | Secret | Correctly answer 10 consecutive distinct questions on their first submission.                                           |
| welcome_back    | 老友归来     | Welcome Back    | 🕰️     | Secret | Return after at least 30 consecutive inactive calendar days and successfully answer a question.                         |
| lucky_discovery | 意外惊喜     | Lucky Discovery | 🎲     | Secret | Successfully answer an Ultra question for the first time, having never previously answered an Ultra question correctly. |

Rules:

- Use the user's configured timezone where available.
- Inactivity is based on actual qualifying learning activity, not login.
- A failed submission is not a successful completion.

## 5. Rarity

| Rarity    | Display Name | Visual Direction |
| --------- | ------------ | ---------------- |
| Common    | Common       | Bronze           |
| Rare      | Rare         | Silver           |
| Epic      | Epic         | Purple           |
| Legendary | Legendary    | Gold             |
| Secret    | Secret       | Concealed/dark   |

Secret is a visibility classification rather than a difficulty ranking.

Use rarity colors only as small accents.

## 6. Hidden Achievement UI Rules

Before unlocking:

- Display a grey silhouette.
- Display a question mark.
- Do not display the achievement name.
- Do not display the achievement description.
- Do not display the unlock condition.
- Do not expose hidden achievement metadata through public frontend responses.

After unlocking:

- Display the official emoji.
- Display Chinese and English names.
- Display the description.
- Display rarity.
- Display the unlock date.

Hidden achievements must still be checked automatically by the backend.

## 7. Explicitly Removed Achievements

Do not implement:

- Unstoppable — 7 consecutive days.
- Iron Will — 30 consecutive days.

Do not reintroduce these achievements under alternative names.

Three-Day Promise remains.

Welcome Back remains because it rewards returning after inactivity rather than maintaining a streak.