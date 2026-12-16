# 40 Git 与协作

- 分支：`main`（可发布）← `feat/<简述>` / `fix/<简述>` / `chore/<简述>`；禁止直推 main。
- 提交信息 Conventional Commits：`feat(api): add order export`；类型 feat/fix/refactor/docs/test/chore/perf/build。
- 一次提交只做一件事；格式化与逻辑分开；禁止「misc/update」这类无信息提交。
- 提交前必须通过：lint + typecheck + 相关测试（见 32）；禁止提交 .env、密钥、大文件、构建产物。
- PR 必须写：动机 / 改动点 / 验证方式（命令或截图）/ 影响与回滚方案；改动 >400 行需拆分。
- 合并用 squash（保留干净历史）；禁止 `push --force` 到共享分支，禁止改写已推送历史。
- 禁止 AI 自行执行：commit、push、merge、rebase、reset --hard、删分支 —— 需用户显式指令。
- 冲突与回滚：优先 `revert` 生成新提交，不用重置历史。
- 版本号 SemVer；发布打 tag 并写 CHANGELOG（见 42、43）。