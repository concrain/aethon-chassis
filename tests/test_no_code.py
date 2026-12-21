"""Chassis has zero logic — only imports, __version__, __all__, and docstrings."""

import ast
import pathlib

_INIT_PATH = (
    pathlib.Path(__file__).resolve().parent.parent
    / "src"
    / "aethon_chassis"
    / "__init__.py"
)


def test_init_is_imports_only():
    init = _INIT_PATH.read_text()
    tree = ast.parse(init)
    for node in ast.iter_child_nodes(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.Expr)):
            continue
        if isinstance(node, ast.Assign):
            for target in node.targets:
                assert isinstance(target, ast.Name) and target.id in (
                    "__version__",
                    "__all__",
                ), (
                    f"Only __version__ and __all__ assignments allowed, "
                    f"found {target.id} at line {node.lineno}"
                )
            continue
        assert False, (
            f"Chassis must not contain logic"
            f" — found {type(node).__name__} at line {node.lineno}"
        )
