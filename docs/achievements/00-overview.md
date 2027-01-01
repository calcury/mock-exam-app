# Achievement System — Architecture & Development Constraints

## 1. Project Objective

Implement a lightweight badge-based achievement system for the existing Flask examination and practice website.

The system rewards meaningful learning milestones, encourages course exploration, and introduces hidden achievements.

### Explicitly excluded

Do NOT implement:
- XP or experience points.
- Level progression.
- Achievement-related currency.
- An additional leaderboard.
- Complex gamification frameworks.

The existing leaderboard and difficulty-based scoring system must remain unchanged.

## 2. Existing Technology

The project uses:
- Python
- Flask
- SQLite
- HTML
- CSS
- Vanilla JavaScript

Reuse the existing technology stack.

Do not introduce Django, ORM frameworks, frontend frameworks, or external achievement services.

Inspect the actual repository before implementation.

## 3. Achievement Architecture

Separate four responsibilities:

1. Achievement definitions.
2. Achievement condition checking.
3. Achievement persistence and retrieval.
4. Achievement notification UI.

Achievement checking must remain independent of the question grading implementation.

The grading process provides reliable attempt information. The achievement module evaluates that information and determines whether new achievements have been unlocked.

## 4. Achievement Scope

Support two scopes.

### Global achievements

- Shared across all courses.
- Unlocked once per user.
- Progress accumulates across courses.

### Course-specific achievements

- Each course has independent achievement progress.
- Unlocking an achievement in one course does not unlock it in another.
- The same achievement definition may be earned independently in multiple courses.

## 5. Historical Data Policy

Historical achievements must be backfilled whenever the existing data can reliably establish eligibility.

Rules:

- Inspect existing database records before migration.
- Reconstruct eligible achievements using verifiable historical data.
- Do not fabricate missing attempt history.
- Do not infer first-submission correctness from current pass/fail status.
- If a condition cannot be established reliably, do not award it retrospectively.
- Begin reliable event tracking from the migration point for information that was not previously recorded.
- Preserve existing progress and user records.

Document which achievements are eligible for historical backfill and which require new activity.

Historical backfill must be idempotent. Running it repeatedly must not duplicate awards.

## 6. Notification Design

Use the combination of:

- Direction A: Minimal Achievement Toast.
- Direction C: Lightweight Celebration Animation.

Requirements:

- Desktop notifications appear at the bottom-left.
- Mobile notifications appear near the bottom center.
- Each notification has an approximately 5-second lifecycle.
- Multiple unlocked achievements are displayed sequentially.
- Every achievement receives its own complete notification.
- Use FIFO ordering.
- Never merge multiple achievements into one notification.
- Notifications must not overlap.

See `03-notification-ui.md`.

## 7. Hidden Achievement Presentation

Unreleased hidden achievements must be represented by:

- A grey silhouette.
- A question mark.
- No visible achievement name.
- No visible description.
- No visible unlock condition.

After unlocking, display the actual emoji, name, description, and rarity.

See `01-achievement-catalog.md`.

## 8. Development Principles

- Keep implementation minimal.
- Reuse existing user and course identifiers.
- Preserve existing database records.
- Use safe incremental migrations.
- Prevent duplicate awards using database constraints.
- Make achievement checking idempotent.
- Ensure transaction safety.
- Separate backend decisions from frontend presentation.
- Do not modify unrelated functionality.

## 9. Development Order

1. Inspect the existing repository.
2. Validate the achievement catalog.
3. Inspect historical data and migration feasibility.
4. Design database changes.
5. Implement the achievement engine.
6. Implement historical backfill.
7. Integrate achievement checking with grading.
8. Implement achievement APIs.
9. Implement notification UI.
10. Run regression and integration tests.

## 10. Acceptance Criteria

- All 22 achievements are supported.
- Global and course-specific scopes work independently.
- Reliable historical achievements are automatically backfilled.
- Unverifiable historical conditions are not fabricated.
- Duplicate unlocks are prevented.
- Multiple achievements produce sequential notifications.
- Each notification lasts approximately 5 seconds.
- Hidden achievements remain concealed until unlocked.
- Existing grading, progress, and leaderboard behavior remains unchanged.
## 11. Existing Code Reuse Policy

Do not automatically implement functionality from scratch.

Before writing new code, inspect the existing repository for reusable implementations.

### Priority 1 — Existing Project Code

The current mock-exam-app repository is the primary reuse source.

Prioritize reusing:

- Existing database connection utilities.
- Existing user identity and authentication.
- Existing course isolation.
- Existing question grading results.
- Existing progress persistence.
- Existing frontend notification components.
- Existing CSS variables, themes, and design tokens.
- Existing migration and testing utilities.

Extend existing implementations when appropriate.

Do not duplicate existing functionality unnecessarily.

### Priority 2 — External Reference Implementations

Inspect the following references where relevant:

- gamified-coding-learning: achievement checking, question completion tracking, badge persistence.
- Tiny Notify: lightweight Vanilla JavaScript toast behavior.
- Matos UI Achievement Toast: notification layout and interaction reference.
- Mekai UI Achievement Toast: badge animation and light-sweep reference.




### Reuse Decision

For every significant reusable implementation, report:

- Original location.
- Relevant functionality.
- Whether it can be reused.
- Required modifications.
- Licensing status.

Prefer extending existing code over introducing another dependency.