"""
Hazard and HazardTable data models (ISO 14971).

A Hazard maps to one regulatory clause atom and carries the
ISO 14971 severity (S) and probability (P) scores (1–3 each).
A PathAssignment links a hazard to a specific execution path in the
source code, identified by path_id (matching LCOV's line-level id).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


@dataclass
class Hazard:
    id: str               # e.g. "H-03"
    description: str      # short failure-mode description
    severity: int         # 1=negligible, 2=moderate, 3=critical (ISO 14971)
    probability: int      # 1=remote, 2=possible, 3=likely (ISO 14971)

    @property
    def risk_score(self) -> int:
        return self.severity * self.probability

    @property
    def acceptable(self) -> bool:
        """ISO 14971 3×3 matrix: any cell with score < 6 is acceptable."""
        return self.risk_score < 6


@dataclass
class PathAssignment:
    """Maps a hazard to one execution path in the source."""
    hazard_id: str
    file: str
    line_start: int
    line_end: int
    path_id: str    # matches LCOV path_id e.g. "src/fastqreader.cpp:L123"


@dataclass
class HazardTable:
    hazards:     List[Hazard]         = field(default_factory=list)
    assignments: List[PathAssignment] = field(default_factory=list)

    def hazard_by_id(self, hazard_id: str) -> Optional[Hazard]:
        for h in self.hazards:
            if h.id == hazard_id:
                return h
        return None

    def paths_for_hazard(self, hazard_id: str) -> List[PathAssignment]:
        return [a for a in self.assignments if a.hazard_id == hazard_id]

    def hazards_for_path(self, path_id: str) -> List[Hazard]:
        hids = {a.hazard_id for a in self.assignments if a.path_id == path_id}
        return [h for h in self.hazards if h.id in hids]

    def high_risk_hazards(self, threshold: int = 6) -> List[Hazard]:
        return [h for h in self.hazards if h.risk_score >= threshold]

    def to_dict(self) -> dict:
        return {
            "hazards": [
                {
                    "id": h.id, "description": h.description,
                    "severity": h.severity, "probability": h.probability,
                }
                for h in self.hazards
            ],
            "assignments": [
                {
                    "hazard_id": a.hazard_id, "file": a.file,
                    "line_start": a.line_start, "line_end": a.line_end,
                    "path_id": a.path_id,
                }
                for a in self.assignments
            ],
        }

    @classmethod
    def from_dict(cls, d: dict) -> HazardTable:
        hazards = [Hazard(**h) for h in d["hazards"]]
        assignments = [PathAssignment(**a) for a in d["assignments"]]
        return cls(hazards=hazards, assignments=assignments)

    @classmethod
    def load(cls, path: str | Path) -> HazardTable:
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
