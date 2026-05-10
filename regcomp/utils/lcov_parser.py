"""
Parse LCOV .info files into a path_coverage dict.

Path-id conventions (match what HazardMapper assigns):
  Line   coverage: "<relative_file>:L<lineno>"
  Branch coverage: "<relative_file>:B<lineno>:<branch_index>"

These match the path_id format used throughout the REGCOMP models.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict


def parse_lcov(info_path: str | Path) -> Dict[str, bool]:
    """
    Return path_id → covered for every line and branch in the LCOV file.

    The file path recorded in SF: lines is used as-is (usually relative
    to the repo root).  If the same path_id appears multiple times, any
    non-zero hit count marks it as covered.
    """
    coverage: Dict[str, bool] = {}
    current_file: str = ""

    with open(info_path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.rstrip()
            if line.startswith("SF:"):
                current_file = line[3:]

            elif line.startswith("DA:"):
                # DA:<lineno>,<hit_count>[,<checksum>]
                parts = line[3:].split(",")
                if len(parts) < 2:
                    continue
                lineno = parts[0]
                hits = int(parts[1]) if parts[1].lstrip("-").isdigit() else 0
                pid = f"{current_file}:L{lineno}"
                coverage[pid] = coverage.get(pid, False) or (hits > 0)

            elif line.startswith("BRDA:"):
                # BRDA:<lineno>,<block>,<branch>,<taken>
                parts = line[5:].split(",")
                if len(parts) < 4:
                    continue
                lineno, _block, branch, taken = parts[:4]
                covered = taken not in ("-", "0")
                pid = f"{current_file}:B{lineno}:{branch}"
                coverage[pid] = coverage.get(pid, False) or covered

            elif line == "end_of_record":
                current_file = ""

    return coverage
