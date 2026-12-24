import ast
from pathlib import Path

MODULES = Path(__file__).parents[1] / "src" / "app" / "modules"
MODULE_RANK = {"devices": 1, "employees": 2, "attendance": 3, "iclock": 4}


def imports_of(path: Path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                yield f"{node.module}.{alias.name}"


def test_modules_depend_one_way_through_services():
    for path in MODULES.glob("*/*.py"):
        module = path.parent.name
        for target in imports_of(path):
            if not target.startswith("src.app.modules."):
                continue
            other, layer = target.split(".")[3:5]
            if other != module:
                assert MODULE_RANK[other] < MODULE_RANK[module], f"{path}: {target}"
                assert layer == "service", f"{path} must use {other}.service"