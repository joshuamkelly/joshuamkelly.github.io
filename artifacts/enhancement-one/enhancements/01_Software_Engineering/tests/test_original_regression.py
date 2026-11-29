"""Compare rescue queries with the preserved original without executing its setup."""

import ast
import json
import re
from pathlib import Path
from types import SimpleNamespace
import pytest
from rescue_dashboard.domain import rescue_query


@pytest.mark.parametrize("category", ["all", "water", "mountain", "disaster", "reset"])
def test_original_query_equivalence(category):
    root = Path(__file__).resolve().parents[3]
    notebook = (
        root
        / "original/CS340_Animal_Rescue/Module Seven/Project Two Guidelines and Rubric.html/ProjectTwoDashboard.ipynb"
    )
    cells = json.loads(notebook.read_text())["cells"]
    source = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "code")
    functions = []
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.name in (
            "breed_regex_query",
            "update_dashboard",
        ):
            node.decorator_list = []
            functions.append(node)
    assert len(functions) == 2
    captured = []

    def read(query):
        captured.append(query)
        return SimpleNamespace(empty=True)

    scope = {
        "re": re,
        "db": SimpleNamespace(read=read),
        "pd": SimpleNamespace(DataFrame=SimpleNamespace(from_records=lambda x: x)),
    }
    exec(
        compile(
            ast.Module(body=functions, type_ignores=[]),
            "<original filter functions>",
            "exec",
        ),
        scope,
    )
    scope["update_dashboard"](category)
    assert captured == [rescue_query(category)]
