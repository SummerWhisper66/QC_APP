# 20 接口契约

- 唯一来源：`docs/api/openapi.yaml` + `packages/shared` 类型。先改契约，再改实现，二者不得漂移。
- 风格：REST，`/api/v1/资源复数`，路径 kebab-case，JSON 字段 camelCase（DB snake_case 由映射层转换）。
- 成功：`{ "data": ..., "meta": { "page", "pageSize", "total" } }`
- 失败：`{ "error": { "code": "USER_NOT_FOUND", "message": "可读文案", "details": [], "traceId": "..." } }`
- HTTP 状态码语义正确：400 参数 / 401 未认证 / 403 无权限 / 404 不存在 / 409 冲突 / 422 校验 / 429 限流 / 5xx 服务端。
- 分页参数统一且服务端强制上限（默认 20，最大 100）；列表禁止无界返回。
- 时间统一 ISO8601 UTC（`2025-01-01T00:00:00Z`）；金额用整数最小单位或字符串 decimal，禁止 float。
- ID 用字符串传输（避免大整数精度问题）；布尔不用 0/1。
- 所有输入服务端校验（类型、范围、枚举、长度）；输出字段白名单序列化，禁止直接吐 ORM 实体。
- GET 必须无副作用；关键写操作支持 `Idempotency-Key`。
- 破坏性变更：升 `/v2` 或先兼容过渡，禁止直接改字段含义/删字段。
- 错误响应禁止暴露堆栈、SQL、内部路径（见 31、33）。