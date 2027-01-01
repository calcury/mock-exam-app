# Achievement Notification UI — Minimal Toast + Celebration Animation

## 1. Design Direction

Adopt a combination of:

### Direction A — Minimal Achievement Toast

A compact, modern notification inspired by productivity applications such as Linear and GitHub.

### Direction C — Lightweight Celebration Animation

Add subtle game-inspired animation to make unlocking feel rewarding.

The final result must combine minimalism with a small sense of celebration.

### Avoid

- Large modal dialogs.
- Full-screen celebration.
- Excessive confetti.
- Complex gold borders.
- Flashing backgrounds.
- Large illustrations.
- Loud sound effects.
- Interruptive animations.

## 2. Position and Dimensions

Desktop:

- Fixed bottom-left.
- Approximately 24px from the left and bottom edges.
- Width approximately 340px.
- Height approximately 100–115px.

Mobile:

- Bottom-center.
- Respect safe-area insets.
- Stay within the viewport.
- Avoid blocking important answer controls.

## 3. Card Structure

### Left

Display the official achievement emoji from `01-achievement-catalog.md`.

Do not replace the emoji with unrelated artwork.

### Right

Display:

1. Small uppercase label: ACHIEVEMENT UNLOCKED.
2. Achievement name.
3. One-line description.
4. Optional rarity indicator.

### Bottom

Display a thin countdown progress bar.

## 4. Visual Styling

- Reuse the existing website theme.
- Support existing light and dark themes.
- Use subtle background, border, and shadow.
- Use rounded corners.
- Keep typography compact.

Rarity accents:

- Common: Bronze.
- Rare: Silver.
- Epic: Purple.
- Legendary: Gold.
- Secret: Muted special accent.

Do not color the entire notification according to rarity.

## 5. Animation Timeline

Each notification has a total visible lifecycle of approximately 5 seconds.

### Stage 1 — Entry

0–400ms:

- Slide in from the bottom-left.
- Use subtle spring easing.
- Avoid excessive bouncing.

### Stage 2 — Badge Appearance

200–700ms:

- Emoji scales from approximately 0.7 to 1.0.
- Add a subtle elastic effect.
- Add one restrained glow or sparkle.

### Stage 3 — Display

Until approximately 4500ms:

- Keep the card stable.
- Progress bar gradually shrinks.
- Do not continuously animate the card.

### Stage 4 — Exit

Approximately 4500–5000ms:

- Fade out.
- Move slightly toward the bottom-left.
- Remove the card after the exit transition.

The lifecycle should total approximately 5 seconds, including entry and exit.

## 6. Multiple Achievement Notifications — Mandatory Sequential Queue

When one answer unlocks multiple achievements:

- Display each achievement in its own notification.
- Use FIFO ordering.
- Each notification receives its own full 5-second lifecycle.
- Never combine multiple achievements into one notification.
- Never overlap notifications.
- Never silently discard queued notifications.

Example:

A user unlocks three achievements simultaneously.

The display sequence must be:

1. Achievement A — approximately 5 seconds.
2. Achievement B — approximately 5 seconds.
3. Achievement C — approximately 5 seconds.

Total uninterrupted display time: approximately 15 seconds.

The queue must preserve the order returned by the backend.

The notification component must be independent of the achievement engine.

## 7. Interaction

- Support manual dismissal.
- Pause countdown when the pointer hovers over the notification.
- Resume countdown when the pointer leaves.
- Support keyboard accessibility.
- Use appropriate screen-reader announcements.

When a notification is manually dismissed, proceed to the next queued notification.

The 5-second duration applies to normal uninterrupted display. Hovering or pausing must not cause premature dismissal.

## 8. Reduced Motion

Respect:

`prefers-reduced-motion: reduce`

When enabled:

- Remove spring animations.
- Remove scaling and particle effects.
- Use simple opacity transitions.
- Preserve notification information and countdown behavior.

## 9. Technical Constraints

Use:

- HTML
- CSS
- Vanilla JavaScript

Do not introduce React, Vue, animation frameworks, or external UI libraries.

Separate:

- Achievement engine.
- Backend notification data.
- Notification queue.
- Notification rendering.
- CSS animations.

The notification component must never decide whether an achievement has been earned.

## 10. Acceptance Criteria

- Desktop notifications appear bottom-left.
- Mobile notifications appear bottom-center.
- Official Emoji icons are used.
- Every notification lasts approximately 5 seconds.
- Entry, badge, progress, and exit animations work.
- Multiple achievements play sequentially.
- Each achievement receives a separate full notification.
- No notifications overlap.
- Hover pauses countdown.
- Manual dismissal works.
- Reduced-motion mode works.
- Existing question interactions are not blocked.

# Phase 0 — Achievement System Repository Audit

Read all four documents under:

`docs/achievements/`

Inspect the current mock-exam-app repository and compare the requirements with the existing implementation.

## 1. Existing Project Inspection

Inspect:

- Flask routes.
- SQLite schema.
- User identity.
- Course isolation.
- Question grading.
- Progress persistence.
- Attempt history.
- Existing frontend components.
- Existing CSS and JavaScript utilities.
- Database migration and testing mechanisms.

Identify existing code that can be extended or reused.

## 2. External Source Code Inspection

Evaluate the following references:

Achievement engine:

https://github.com/rrubhanshu-dev/gamified-coding-learning

Notification implementation:

https://github.com/rohit-chouhan/tiny-notify

Visual references:

https://www.matos-ui.com/docs/components/achievement-toast

https://ui.mekaigames.com/components/achievement-toast

For each reference:

- Identify relevant functionality.
- Inspect available source code.
- Check licensing.
- Determine whether direct code reuse is permitted.
- Recommend reuse, adaptation, or visual reference only.

Do not copy code from repositories without an appropriate license or authorization.

## 3. Requirement Conflict Analysis

Check all 22 achievements against the existing database and grading workflow.

Identify:

- Achievements that can be reconstructed from historical data.
- Achievements that require new attempt-event tracking.
- Achievements whose historical eligibility cannot be established.
- Missing course or topic relationships.
- Timezone and activity tracking limitations.
- Duplicate unlock risks.

## 4. UI Audit

Inspect the existing frontend and determine:

- Whether a reusable notification component already exists.
- Whether the existing theme supports the proposed design.
- Where the notification should be mounted.
- How to implement the FIFO queue.
- Whether an existing animation utility can be reused.

The design target is Matos UI + Mekai UI visual guidance, with lightweight Vanilla JavaScript behavior inspired by Tiny Notify.

## 5. Output

Produce a structured audit report containing:

1. Existing architecture.
2. Existing reusable code.
3. External reusable code and licensing assessment.
4. Achievement feasibility matrix.
5. Historical migration feasibility.
6. UI implementation plan.
7. Conflicts and required decisions.
8. Recommended development sequence.

## Strict Restrictions

This phase is READ-ONLY.

Do not:

- Modify files.
- Create files.
- Delete files.
- Format existing files.
- Modify the database.
- Install dependencies.
- Run migrations.
- Change application behavior.

Only inspect, analyze, and report.

The final output must be an implementation plan, not an implementation.