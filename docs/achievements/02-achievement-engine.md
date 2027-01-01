# Achievement Engine — Database & Business Logic

## 1. Architecture

Implement an independent achievement module.

Suggested structure:

```text
achievements/
    __init__.py
    definitions.py
    checker.py
    queries.py
    backfill.py
```

Adapt to the actual repository structure.

Do not introduce an unnecessary event-processing framework.

## 2. Database Requirements

Use the existing SQLite connection utilities.

### achievements

Stores achievement definitions:

- id
- code
- name
- description
- icon
- rarity
- scope
- hidden
- requirement metadata

### user_achievements

Stores unlocked achievements:

- id
- existing user identifier
- achievement_id
- scope_key
- unlocked_at

Use a unique constraint for user, achievement, and scope.

Global scope must be distinct from individual course scopes.

### question_attempt_events

Add this table only if the existing records cannot provide the required history.

Record:

- User identifier.
- Course identifier.
- Question identifier.
- Submission result.
- Whether this was the first submission.
- Submission timestamp.

Use the existing grading result as the source of truth.

### user_activity

Track valid learning activity.

Record:

- User identifier.
- Activity date.
- Relevant course identifier if necessary.

Use a uniqueness constraint to prevent duplicate daily activity records.

## 3. Achievement Evaluation

Provide a centralized checker.

Suggested interface:

```python
check_achievements(username, course_id)
```

The checker should:

1. Load relevant user progress and historical events.
2. Evaluate global achievements.
3. Evaluate course-specific achievements.
4. Evaluate hidden achievements.
5. Identify newly unlocked achievements.
6. Persist newly unlocked achievements safely.
7. Return newly unlocked achievements.

The checker must be idempotent.

## 4. Historical Backfill

Historical data policy: automatically grant every achievement whose conditions can be reliably reconstructed from existing records.

Implement a dedicated backfill operation.

### Backfill procedure

1. Inspect existing progress and attempt records.
2. Identify which achievement conditions are fully supported by historical data.
3. Reconstruct eligibility using authoritative records.
4. Grant qualifying achievements.
5. Record the unlock timestamp according to the best available historical evidence.
6. If the exact historical unlock time cannot be established, use a clearly documented migration timestamp rather than inventing one.
7. Record which conditions could not be reconstructed.
8. Start collecting missing historical information from the migration point onward.

### Important restrictions

Never infer:

- First-submission correctness from a current pass status.
- Consecutive correct submissions from a simple completion count.
- Previous incorrect attempts from the latest status alone.
- Historical local activity times from timestamps that lack reliable timezone information.

If evidence is insufficient, do not award that achievement retrospectively.

Historical backfill must be safe to run repeatedly.

It must never duplicate existing awards or revoke valid achievements.

### Backfill report

Produce a report containing:

- Achievement code.
- Eligible users.
- Awards created.
- Awards skipped.
- Reason for skipping.
- Historical evidence used.
- Whether future event tracking is required.

## 5. Important Condition Semantics

### Distinct question counting

Count distinct successfully completed question IDs.

Repeated submissions do not increase the count.

### First submission

A first-submission success means the earliest recorded submission for a question was correct.

Do not confuse this with the first successful attempt.

### Ice Cold

- Evaluate chronological distinct-question attempts.
- Each question must be correct on its first submission.
- A failed first submission resets the sequence.
- Repeated submissions must not artificially extend the sequence.

### Comeback Kid

Count incorrect submissions for the same user, course, and question.

Unlock after at least three incorrect attempts followed by success.

### Perfect Course

The user must have answered every eligible published question correctly on its first submission.

New questions published after unlocking must not revoke the award.

### Topic Master

Use existing topic and question relationships.

Only published questions belonging to the relevant topic count.

### Course Graduate

Use eligible published questions in the course at evaluation time.

### No More Gaps

Identify questions the user previously answered incorrectly.

Unlock when all questions in that set have subsequently been answered correctly.

Do not require completion of questions the user never attempted.

### Welcome Back

Use the last qualifying learning activity.

Require at least 30 consecutive inactive calendar days before the returning successful answer.

## 6. Time and Timezone

Use the user's configured timezone where available.

Time-dependent achievements:

- Three-Day Promise.
- Night Owl.
- Early Bird.
- Welcome Back.

Store timestamps consistently and convert them for local calendar evaluation.

Do not blindly use the server timezone.

## 7. Transaction Safety

Coordinate:

- Recording attempts.
- Updating progress.
- Recording daily activity.
- Checking achievements.
- Persisting newly unlocked achievements.

Use SQLite transactions and uniqueness constraints.

Avoid duplicate awards under concurrent requests.

Do not silently ignore database errors.

## 8. API Requirements

Provide minimum necessary interfaces:

- Retrieve achievement definitions.
- Retrieve unlocked achievements.
- Retrieve course-specific achievements.
- Return newly unlocked achievements after grading.

Before unlocking, hidden achievement details must remain concealed in user-facing responses.

The backend remains the authority for all achievement decisions.

## 9. Testing

Test:

- First successful answer.
- Repeated submissions.
- Global accumulation across courses.
- Independent course achievements.
- Difficulty achievements.
- Three consecutive learning days.
- Three incorrect attempts followed by success.
- Ten consecutive first-submission successes.
- Perfect Course.
- Topic Master.
- Course Graduate.
- No More Gaps.
- Hidden achievement visibility.
- Historical backfill.
- Repeated backfill.
- Duplicate unlock prevention.
- Insufficient historical evidence.
- Transaction safety.

Existing grading, progress, and leaderboard tests must continue passing.

## 10. Existing Achievement Code Reuse

Before implementing the achievement engine, inspect the original gamified-coding-learning repository:

https://github.com/rrubhanshu-dev/gamified-coding-learning

Relevant source files:

- `logic.py`
- `database.py`

Study the following implementations:

- `check_badge_unlock()`
- `record_question_completion()`
- `check_question_completion()`
- `badges`
- `user_badges`
- `question_completions`

Use them to evaluate:

- Achievement condition checking.
- Duplicate unlock prevention.
- Question completion tracking.
- Historical attempt recording.
- Badge persistence.

Do not copy source code directly unless its licensing permits reuse or the author has granted permission.

The existing mock-exam-app implementation takes priority over external reference code.

Adapt the useful ideas to the existing username-based identity, course isolation, and SQLite schema.

Do not introduce XP, levels, or unrelated gamification functionality from the reference application.