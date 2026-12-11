import ast
from pathlib import Path

def get_functions(path):
    try:
        src = Path(path).read_text(encoding="utf-8")
        tree = ast.parse(src)
    except (SyntaxError, UnicodeDecodeError, ValueError):
        return
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.end_lineno - node.lineno >= 4:   # skip tiny ones
                yield {"name": node.name, "start": node.lineno,
                       "end": node.end_lineno,
                       "code": ast.get_source_segment(src, node)}