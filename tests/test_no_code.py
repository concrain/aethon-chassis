"""Chassis has zero logic — only imports, assignments, and docstrings."""
import ast
import pathlib

ALLOWED_TOP_LEVEL = (ast.Import, ast.ImportFrom, ast.Expr, ast.Assign)


def test_init_is_imports_only():
    init = pathlib.Path("src/aethon_chassis/__init__.py").read_text()
    tree = ast.parse(init)
    for node in ast.iter_child_nodes(tree):
        assert isinstance(node, ALLOWED_TOP_LEVEL), (
            f"Chassis must not contain logic"
            f" — found {type(node).__name__} at line {node.lineno}"
        )
