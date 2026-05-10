"""
Lightweight code-path extraction for C/C++ and Python source trees.

For C/C++: uses ctags (universal-ctags) to list function-level paths.
           Falls back to an empty list if ctags is unavailable.
For Python: uses the stdlib ast module; no external dependency.

Returns CodePath objects whose path_id field matches the LCOV line
path_id format: "<relative_file>:L<line_start>".
"""
from __future__ import annotations

import ast
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class CodePath:
    path_id:    str   # "<rel_file>:L<line_start>"  — matches LCOV format
    file:       str   # relative file path
    line_start: int
    line_end:   int
    signature:  str   # compact function/method signature
    context:    str   # first + last statement, for LLM prompts


def extract_python_paths(repo_root: str | Path) -> List[CodePath]:
    """Extract function-level paths from all .py files under repo_root."""
    paths: List[CodePath] = []
    root = Path(repo_root)

    for py_file in sorted(root.rglob("*.py")):
        rel = str(py_file.relative_to(root))
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            line_start = node.lineno
            line_end   = node.end_lineno or line_start
            args_str   = ", ".join(a.arg for a in node.args.args)
            sig        = f"{node.name}({args_str})"
            stmts      = node.body
            first = ast.unparse(stmts[0])[:120]  if stmts           else ""
            last  = ast.unparse(stmts[-1])[:120] if len(stmts) > 1  else ""
            ctx   = f"first: {first}  last: {last}"
            pid   = f"{rel}:L{line_start}"
            paths.append(CodePath(pid, rel, line_start, line_end, sig, ctx))

    return paths


def extract_cpp_paths(repo_root: str | Path) -> List[CodePath]:
    """
    Extract function-level paths from .cpp/.cu/.c/.h files via ctags.

    Requires universal-ctags (apt install universal-ctags).
    Returns [] silently if ctags is unavailable or fails.
    """
    root = Path(repo_root)
    try:
        result = subprocess.run(
            ["ctags", "--output-format=json", "-R",
             "--languages=C,C++", "--fields=+ne", "."],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=120,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return []

    paths: List[CodePath] = []
    for raw in result.stdout.splitlines():
        try:
            tag = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if tag.get("kind") not in ("function", "method"):
            continue
        file       = tag.get("path", "")
        line_start = int(tag.get("line", 0))
        end_field  = tag.get("end")
        line_end   = int(end_field.get("line", line_start)) if isinstance(end_field, dict) else line_start
        sig        = tag.get("name", "?") + tag.get("signature", "")
        pid        = f"{file}:L{line_start}"
        paths.append(CodePath(pid, file, line_start, line_end, sig, ""))

    return paths
