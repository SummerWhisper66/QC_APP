# 10 架构与目录

## 目录（新增文件必须落到既有结构，不随意造顶层目录）
apps/web        前端（可独立构建为静态产物）
apps/api        后端（无状态 HTTP 服务）
packages/shared 仅共享：类型、API 契约、常量、纯函数（无 IO、无框架依赖）
infra/          Docker、部署、CI 配置
docs/           文档与契约（docs/api/openapi.yaml）
scripts/        跨平台脚本（Node/Python，不写 shell 专属语法）

## 依赖方向（单向，禁止循环）
web / mobile → shared ← api
- 前端禁止 import 后端代码；后端禁止 import 前端代码。
- shared 里禁止放业务实现、密钥、环境读取逻辑。

## 分层
- 后端：controller（校验/序列化）→ service（业务/事务）→ repository（数据访问）。
- 前端：view（组件）→ state（状态/查询）→ lib/api（唯一请求出口）。
- 禁止跨层调用（controller 直连 DB、组件直发 fetch）。

新增模块前：先说明「放哪、为什么、影响谁」，确认后再写。