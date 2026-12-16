# 35 命名

- 术语先查 02，禁止自造同义词；禁止拼音、无意义缩写（`data2`、`tmpFn`、`flag1`）。
- 大小写：文件 kebab-case（组件文件按框架惯例 PascalCase）；类/类型 PascalCase；
  变量/函数 camelCase（Python snake_case）；常量 UPPER_SNAKE；DB snake_case（见 23）。
- 函数用动词开头：`get/list/create/update/delete/parse/build/validate/ensure`；
  返回布尔用 `is/has/can/should`；副作用函数名必须体现动作（`saveOrder` 而非 `order`）。
- 集合用复数（`users`），单值用单数；映射用 `xByY`（`userById`）；计数量词明确（`count/total/index`）。
- 单位与类型进名字：`timeoutMs`、`sizeBytes`、`priceCents`、`createdAtUtc`；禁止裸 `time`、`size`。
- 禁止否定式布尔（`isNotReady`）；禁止 `temp/new/old/final/real` 之类无信息前缀。
- 缩写只允许通用且团队一致（id/url/api/db/ctx/cfg）；同一缩写全仓库唯一含义。
- 名字长度与作用域成正比：循环内 `i` 可以，导出 API 必须完整语义。
- 测试命名描述行为：`should_<结果>_when_<条件>`；错误码命名见 20、02。
- 重命名必须全仓库一致（含文档与契约），用工具重构而非手改（见 46）。
