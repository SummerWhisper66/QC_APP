# 12 跨平台与跨设备

## 设备与系统
- 移动优先响应式；断点统一：sm 640 / md 768 / lg 1024 / xl 1280。
- 触控目标 ≥ 44×44px；hover 不得是唯一交互入口；必须支持键盘操作。
- 用 `100dvh` 而非 `100vh`；适配刘海安全区 `env(safe-area-inset-*)`。
- 禁止 UA 嗅探做功能分支，改用特性检测；iOS/Android 差异用能力探测 + 兜底。
- 输入控件用正确 `type`/`inputmode`；避免依赖右键、双击、窗口尺寸假设。

## 开发与构建（Win / macOS / Linux 一致）
- npm/构建脚本禁止 shell 专属语法：`rm -rf`、`cp`、`export VAR=`、`VAR=x cmd`、`&&` 长链。
  统一用 Node 脚本或跨平台工具（rimraf / shx / cross-env）。
- 文件名统一小写 kebab-case；禁止仅大小写不同的同名文件（macOS 不敏感、Linux 敏感）。
- 换行 LF、编码 UTF-8 无 BOM；必须有 `.gitattributes`（`* text=auto eol=lf`）与 `.editorconfig`。
- 不依赖本机全局工具与个人配置；所需运行时版本写入 01 与 `.nvmrc`/`.python-version`。
- 路径处理见 13；时间/编码/文案见 34。

## 验收
- 交付前至少验证：一个桌面浏览器 + 移动视口（375px）+ 一个非当前开发系统（CI 跑 windows + ubuntu）。