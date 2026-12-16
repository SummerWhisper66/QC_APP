# 13 路径与可复现

## 禁止
- 绝对路径：`C:\...`、`/Users/...`、`/home/...`、`/tmp/...`、写死盘符或用户名。
- 硬编码 `\` 或 `/` 拼接；`../../../..` 越出仓库根；写死本机 IP、端口、域名。

## 必须
- 项目内路径以「仓库根 / 当前文件」为基准解析：
  - Node：`path.resolve(fileURLToPath(new URL('.', import.meta.url)), '..')`
  - Python：`Path(__file__).resolve().parents[n]`
- 拼接一律 `path.join/resolve`（Python `Path` / `/` 运算符）；URL 用 `URL` 对象。
- 临时目录用 `os.tmpdir()` / `tempfile`；可写数据目录由 `DATA_DIR` 指定，默认仓库内 `.data/`（gitignore）。
- 路径含空格与中文必须正常工作（脚本参数加引号）。
- 前端静态资源用相对 URL + 构建 base 配置，不写死绝对域名。
- 上传/下载文件名做安全清洗，禁止路径穿越（`..`）。

## 可复现（他人 clone 即可跑）
- 提供 `.env.example`（全部键 + 安全默认值 + 注释），README 三步启动：安装 → 复制 env → 启动。
- 依赖锁定文件必须提交；外部服务用 `infra/docker-compose.yml` 一键起。
- 禁止「我本机能跑」的隐含前提：全局工具、手动改 hosts、手动建目录、手动改权限都要写进脚本或文档。