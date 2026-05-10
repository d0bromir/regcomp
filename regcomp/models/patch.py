"""Patch and TestCase data models."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class TestCase:
    name: str
    language: str    # "cpp", "python", or "bash"
    content: str     # full test function or script body
    hazard_id: str   # which hazard this test targets
    path_id: str     # which execution path it exercises


@dataclass
class Patch:
    target_file: str
    diff: str           # unified diff string (may be empty if test-only)
    hazard_id: str
    rationale: str      # one-sentence entry for the qualification report
    tests: List[TestCase] = field(default_factory=list)
