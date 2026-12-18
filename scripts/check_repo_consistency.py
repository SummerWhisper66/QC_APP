#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""仓库一致性检查（防止『多处手工同步清单』与线程停止写法再次漂移）。

用法（仓库根目录）：
    .conda/python.exe scripts/check_repo_consistency.py
    .conda/python.exe scripts/check_repo_consistency.py --root <另一份仓库根>

检查项：
  1. 注册表/打包配置一致：APP_SPECS ↔ APP_DETAILS ↔ build_exe.spec ↔ 目录/包；
  2. 交付名一致：APP_NAME 是唯一来源，spec/打包脚本/文档与之一致；
  3. 线程停止写法：全仓禁止 QThread.terminate()（必须协作式取消）；
  4. 验证与文档资产：launcher.qss / pyrightconfig.json / 验证技能 / .gitignore 例外 / README 关键说明。

退出码 0 表示全部通过，1 表示存在不一致。
"""
import argparse
import ast
import io
import json
import re
import sys
import tokenize
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".conda", "build", "dist", ".git", "__pycache__", ".verify-evidence", ".idea", ".vscode"}


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _parse(path: Path) -> ast.AST:
    return ast.parse(_text(path), filename=str(path))


def _find_assign(tree: ast.AST, name: str):
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == name:
                    return node.value
    return None


def _assign_literal(tree: ast.AST, name: str):
    node = _find_assign(tree, name)
    if node is None:
        raise KeyError(name)
    return ast.literal_eval(node)


def _string_constants(node) -> set:
    result = set()
    if node is None:
        return result
    for item in ast.walk(node):
        if isinstance(item, ast.Constant) and isinstance(item.value, str):
            result.add(item.value)
    return result


# ---------------------------------------------------------------------------
# 1. 注册表 / 打包配置一致
# ---------------------------------------------------------------------------
def check_registry_sync(root: Path):
    errors = []
    launcher_path = root / "应用程序入口.py"
    spec_path = root / "build_exe.spec"
    try:
        launcher_tree = _parse(launcher_path)
        app_specs = _assign_literal(launcher_tree, "APP_SPECS")
        app_details = _assign_literal(launcher_tree, "APP_DETAILS")
    except Exception as exc:  # noqa: BLE001
        return [f"无法解析 {launcher_path.name} 的 APP_SPECS/APP_DETAILS: {exc}"]

    if not isinstance(app_specs, dict) or not isinstance(app_details, dict):
        return ["APP_SPECS 或 APP_DETAILS 不是 dict 字面量"]

    spec_keys, detail_keys = set(app_specs), set(app_details)
    if spec_keys != detail_keys:
        errors.append(
            "APP_SPECS 与 APP_DETAILS 键不一致：仅注册表=%s，仅文案=%s"
            % (sorted(spec_keys - detail_keys), sorted(detail_keys - spec_keys))
        )

    spec_text = _text(spec_path)
    try:
        spec_tree = _parse(spec_path)
        sub_app_modules = _assign_literal(spec_tree, "sub_app_modules")
        pathex_consts = _string_constants(_find_assign(spec_tree, "pathex_list"))
    except Exception as exc:  # noqa: BLE001
        return [f"无法解析 build_exe.spec 的 sub_app_modules/pathex_list: {exc}"]

    for app_name, spec in app_specs.items():
        for field in ("title", "dirs", "module", "class"):
            if not spec.get(field):
                errors.append(f"APP_SPECS[{app_name!r}] 缺少字段 {field}")
        dirs = spec.get("dirs") or []
        module = spec.get("module") or ""
        root_pkg = module.split(".")[0] if module else ""

        for d in dirs:
            if not (root / d).is_dir():
                errors.append(f"APP_SPECS[{app_name!r}] 目录不存在: {d}")
            if d not in pathex_consts:
                errors.append(f"build_exe.spec pathex_list 缺少目录: {d}")
            if root_pkg and f"{d}/{root_pkg}" not in spec_text:
                errors.append(f"build_exe.spec datas 缺少包目录: {d}/{root_pkg}")

        if root_pkg:
            if not any((root / d / root_pkg).is_dir() for d in dirs):
                errors.append(f"APP_SPECS[{app_name!r}] 模块包目录不存在: {root_pkg}")
            if root_pkg not in sub_app_modules:
                errors.append(f"build_exe.spec sub_app_modules 缺少: {root_pkg}")
        if module and f"'{module}'" not in spec_text and f'"{module}"' not in spec_text:
            errors.append(f"build_exe.spec hiddenimports 缺少模块: {module}")

    for app_name, detail in app_details.items():
        for field in ("label", "desc", "note", "tip"):
            if field not in detail:
                errors.append(f"APP_DETAILS[{app_name!r}] 缺少字段 {field}")
        if not str(detail.get("label", "")).strip():
            errors.append(f"APP_DETAILS[{app_name!r}] label 为空")
        if not str(detail.get("desc", "")).strip():
            errors.append(f"APP_DETAILS[{app_name!r}] desc 为空")

    if not re.search(r"\(\s*['\"]launcher\.qss['\"]\s*,\s*['\"]\.['\"]\s*\)", spec_text):
        errors.append("build_exe.spec datas 缺少 ('launcher.qss', '.')")
    return errors


# ---------------------------------------------------------------------------
# 2. 交付名 / 显示名唯一来源
# ---------------------------------------------------------------------------
def check_display_name(root: Path):
    errors = []
    launcher_path = root / "应用程序入口.py"
    try:
        launcher_text = _text(launcher_path)
        launcher_tree = _parse(launcher_path)
        app_name = _assign_literal(launcher_tree, "APP_NAME")
    except Exception as exc:  # noqa: BLE001
        return [f"应用程序入口.py 缺少 APP_NAME 常量: {exc}"]
    if not isinstance(app_name, str) or not app_name.strip():
        return ["APP_NAME 必须是非空字符串"]

    # APP_NAME 在入口文件中应只出现一次（定义处）；标题等都引用常量
    literal_count = 0
    for tok in tokenize.generate_tokens(io.StringIO(launcher_text).readline):
        if tok.type == tokenize.STRING:
            try:
                value = ast.literal_eval(tok.string)
            except Exception:  # noqa: BLE001
                continue
            if value == app_name:
                literal_count += 1
    if literal_count != 1:
        errors.append(
            f"应用程序入口.py 中 '{app_name}' 字面量出现 {literal_count} 次（应仅 APP_NAME 定义 1 次，其余引用常量）"
        )

    spec_text = _text(root / "build_exe.spec")
    if not re.search(r"name\s*=\s*['\"]" + re.escape(app_name) + r"['\"]", spec_text):
        errors.append(f"build_exe.spec 的 EXE name 应为 '{app_name}'")

    for script in ("打包应用程序.bat", "打包应用程序.ps1"):
        if f"{app_name}.exe" not in _text(root / script):
            errors.append(f"{script} 未指向 dist\\{app_name}.exe")

    readme = _text(root / "README.md")
    if not readme.startswith(f"# {app_name}"):
        errors.append(f"README.md 标题应以 '# {app_name}' 开头")
    if f"dist/{app_name}.exe" not in readme and f"dist\\{app_name}.exe" not in readme:
        errors.append(f"README.md 未提及交付物 dist/{app_name}.exe")

    pack_doc = _text(root / "打包说明.md")
    if f"{app_name}.exe" not in pack_doc:
        errors.append(f"打包说明.md 未提及 {app_name}.exe")

    for doc in ("CLAUDE.md", ".ai/rules/01-project.md"):
        if app_name not in _text(root / doc):
            errors.append(f"{doc} 未包含当前项目名 {app_name}")
    if f"dist/{app_name}.exe" not in _text(root / ".ai/rules/01-project.md"):
        errors.append(f".ai/rules/01-project.md 未包含交付物 dist/{app_name}.exe")
    return errors


# ---------------------------------------------------------------------------
# 3. 线程停止必须协作式，禁止 QThread.terminate()
# ---------------------------------------------------------------------------
def check_thread_stop_safety(root: Path):
    errors = []
    for path in root.rglob("*.py"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"), filename=str(path))
        except (OSError, SyntaxError):
            continue
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "terminate"
            ):
                rel = path.relative_to(root)
                errors.append(f"{rel}:{node.lineno}: 禁止 QThread.terminate()，请改为协作式取消")
    return errors


# ---------------------------------------------------------------------------
# 4. 验证/文档/工具配置资产
# ---------------------------------------------------------------------------
def check_docs_and_assets(root: Path):
    errors = []
    required_files = [
        "launcher.qss",
        "pyrightconfig.json",
        ".claude/skills/verify-yangyang-box/SKILL.md",
        ".claude/skills/verify-yangyang-box/verify.py",
        ".claude/skills/verify-yangyang-box/features/README.md",
        "scripts/check_repo_consistency.py",
    ]
    for rel in required_files:
        if not (root / rel).exists():
            errors.append(f"缺少验证/配置资产: {rel}")

    readme = _text(root / "README.md") if (root / "README.md").exists() else ""
    for token in (
        "launcher.qss",
        "pyrightconfig.json",
        "verify-yangyang-box/verify.py",
        ".verify-evidence",
        "check_repo_consistency.py",
    ):
        if token not in readme:
            errors.append(f"README.md 缺少当前工程说明: {token}")

    claude = _text(root / "CLAUDE.md") if (root / "CLAUDE.md").exists() else ""
    if "check_repo_consistency.py" not in claude:
        errors.append("CLAUDE.md 缺少『规则与执行手段』检查清单引用")

    config_path = root / "pyrightconfig.json"
    if config_path.exists():
        try:
            cfg = json.loads(_text(config_path))
            if cfg.get("typeCheckingMode") != "basic":
                errors.append("pyrightconfig.json typeCheckingMode 应为 basic")
            for key in (
                "reportUnknownMemberType",
                "reportUnknownVariableType",
                "reportUnknownArgumentType",
                "reportUnknownParameterType",
                "reportUnknownLambdaType",
                "reportMissingParameterType",
                "reportMissingTypeArgument",
            ):
                if cfg.get(key) != "none":
                    errors.append(f"pyrightconfig.json 缺少 {key}: 'none'")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"pyrightconfig.json 无法解析: {exc}")

    gitignore = _text(root / ".gitignore") if (root / ".gitignore").exists() else ""
    for token in (".claude/*", "!.claude/skills/", ".verify-evidence/"):
        if token not in gitignore:
            errors.append(f".gitignore 缺少规则: {token}")
    return errors


CHECKS = [
    ("registry_sync", check_registry_sync),
    ("display_name", check_display_name),
    ("thread_stop_safety", check_thread_stop_safety),
    ("docs_and_assets", check_docs_and_assets),
]


def main():
    parser = argparse.ArgumentParser(description="仓库一致性检查")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="仓库根目录（默认当前项目根）")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    failed = False
    for name, func in CHECKS:
        errors = func(root)
        if errors:
            failed = True
            print(f"[FAIL] {name} ({len(errors)})")
            for err in errors:
                print(f"  - {err}")
        else:
            print(f"[PASS] {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())