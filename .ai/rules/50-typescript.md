# 50 TypeScript / JavaScript

- `strict: true` + `noUncheckedIndexedAccess` + `exactOptionalPropertyTypes`；禁止 `any`（用 `unknown` + 收窄）。
- 禁止 `as` 强断言与 `!` 非空断言绕过检查；必要时注释理由并加运行时校验（见 39）。
- 用 `type` 描述数据与联合，`interface` 描述可扩展契约；导出类型显式标注返回类型。
- 运行时校验用 zod/valibot，schema 与类型单一来源（`z.infer`），禁止类型与校验各写一份。
- 异步：一律 async/await；禁止裸 `.then` 链与浮动 Promise（`no-floating-promises`）；
  并发用 `Promise.all` 且必须处理部分失败（`allSettled`）。
- 禁止 `==`、`var`、隐式类型转换；用 `===`、`const` 优先；数组/对象拷贝显式（结构化克隆或展开）。
- 模块：只用 ESM；禁止 `require` 混用；路径用别名 `@/`（tsconfig + 构建同步），禁止深层相对路径（见 13）。
- Node 端路径用 `node:path` + `import.meta.url`；禁止 `__dirname` 在 ESM 里 hack（见 13）。
- React：组件 props 显式类型；禁止 `useEffect` 里做数据获取（用 Query，见 21）；
  effect 必须写清依赖与清理；列表 key 用稳定 id 禁止 index。
- 禁止在组件里定义大常量/函数导致重渲染；派生值用计算而非 state（见 38）。
- 错误：抛 `Error` 子类（见 37）；`catch (e: unknown)` 后先收窄再使用。
- 工具链：ESLint + Prettier + tsc --noEmit 全部进 CI（见 42、92）。
