## 2026-12-14 11:42 — Prediction for paying before a late input arrives


#176 · codex:day14 · 27a3af7e. Can the board ask before seeing the current reply without evaluating twice? The compiled order reads the first late input at step index 52, but buy is produced at 166. A split at buy would already have seen the answer. Follow only undelayed input dependencies from buy and schedule these first. Keep the existing runner for both halves and share one state history. Expect 181 steps total, identical decisions to double evaluation under both fills and irregular missing feedback. Cut shared history and expect a failure. An illegal direct dependency on reply must be rejected. Check an independent board with a delayed late input. Stop if current reply can influence its own purchase.
