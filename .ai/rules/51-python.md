# 51 Python

- 目标版本写入 01 与 `.python-version`；全量类型注解（公共函数必须），`mypy`/`pyright` 进 CI。
- 工具链：`ruff`（lint + format）+ `pytest`；依赖与环境用 `uv`/`poetry` 锁定，禁止裸 `pip install` 到全局。
- 路径用 `pathlib.Path`，基于 `__file__` 解析；读写文件显式 `encoding="utf-8"`（见 13、34）。
- 数据建模用 `dataclass(frozen=True)` 或 pydantic；边界校验用 pydantic（见 39）。
- 禁止可变默认参数（`def f(x=[])`）；禁止裸 `except:`；捕获具体异常并保留 `raise ... from e`（见 37）。
- 异步：IO 密集用 async；禁止在 async 里调用阻塞函数（用 `to_thread`）；禁止 `time.sleep` 于协程。
- 时间与随机通过注入的 clock/seed 获取，禁止直接 `datetime.now()`（见 34、38）。
- 导入顺序与绝对导入统一（`from app.domain import ...`）；禁止 `from x import *` 与循环导入。
- 日志用 `logging`/structlog 模块级 logger，禁止 `print`（见 33）；f-string 只用于展示，日志用参数化。
- 资源用 `with`；数据库会话与事务边界在 service 层（见 22）。
- 测试用 pytest fixture + 临时目录，禁止依赖执行顺序与真实网络（见 32）。
