"""
Data model for the Regulatory Requirement Graph (RRG).

A ClauseAtom is one minimal, independently testable assertion extracted
from a regulatory standard.  Supported standards:
  IEC 62304, ISO 14971, EU IVDR 2017/746, EN ISO 13485, ISO 15189,
  MDCG 2019-11, MDCG 2020-1, MDCG 2021-6, MDCG 2021-24, MDCG 2022-2.
The RRG stores atoms as nodes and typed dependency/conflict edges.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import List, Optional


class EdgeType(str, Enum):
    SATISFIES      = "satisfies"       # control for source also discharges target
    DEPENDS_ON     = "depends_on"      # source cannot be closed without closing target
    CONFLICTS_WITH = "conflicts_with"  # controls are mutually exclusive under Class B


@dataclass
class ClauseAtom:
    id: str                  # e.g. "IEC62304-5.5.2-nonzero-exit"
    standard: str            # e.g. "IEC 62304"
    clause: str              # e.g. "§5.5.2"
    assertion: str           # the testable claim, one sentence
    testable: bool = True
    class_b_applicable: bool = True


@dataclass
class RRGEdge:
    source_id: str
    target_id: str
    edge_type: EdgeType


@dataclass
class RegulatoryRequirementGraph:
    atoms: List[ClauseAtom] = field(default_factory=list)
    edges: List[RRGEdge]    = field(default_factory=list)

    def atom_by_id(self, atom_id: str) -> Optional[ClauseAtom]:
        for a in self.atoms:
            if a.id == atom_id:
                return a
        return None

    def outgoing(
        self, atom_id: str, edge_type: Optional[EdgeType] = None
    ) -> List[RRGEdge]:
        return [
            e for e in self.edges
            if e.source_id == atom_id
            and (edge_type is None or e.edge_type == edge_type)
        ]

    def to_dict(self) -> dict:
        return {
            "atoms": [
                {
                    "id": a.id, "standard": a.standard, "clause": a.clause,
                    "assertion": a.assertion, "testable": a.testable,
                    "class_b_applicable": a.class_b_applicable,
                }
                for a in self.atoms
            ],
            "edges": [
                {"source": e.source_id, "target": e.target_id,
                 "type": e.edge_type.value}
                for e in self.edges
            ],
        }

    @classmethod
    def from_dict(cls, d: dict) -> RegulatoryRequirementGraph:
        atoms = [ClauseAtom(**a) for a in d["atoms"]]
        edges = [
            RRGEdge(e["source"], e["target"], EdgeType(e["type"]))
            for e in d["edges"]
        ]
        return cls(atoms=atoms, edges=edges)

    @classmethod
    def load(cls, path: str | Path) -> RegulatoryRequirementGraph:
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
