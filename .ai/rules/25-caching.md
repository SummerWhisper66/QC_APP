# 25 缓存

- 缓存必须声明：key 规范 / TTL / 失效触发点 / 一致性要求。无失效方案的缓存禁止上线。
- key 规范：`<app>:<env>:<domain>:<id>:<version>`；含环境前缀，禁止跨环境共享（见 14）。
- 结构或语义变更必须升 key 版本，禁止依赖「等它过期」。
- 写操作后主动失效相关 key；读多写少用 cache-aside；禁止缓存权限判定结果与用户敏感数据长期驻留。
- 防击穿：热点 key 加互斥/单飞；防雪崩：TTL 加随机抖动；防穿透：空值短 TTL 或布隆过滤。
- HTTP 缓存：静态资源内容哈希 + 长缓存；HTML/`config.json` 不缓存；API 默认 `no-store`，
  需缓存时显式 ETag/Cache-Control 并说明。
- 前端缓存（Query/SWR）必须定义 staleTime 与失效键；禁止手动改缓存对象绕过失效机制。
- 本地存储（localStorage/IndexedDB）只放非敏感、可重建数据，带 schema 版本号与迁移/清理逻辑。
