"""
RegParser agent — extract clause atoms from regulatory standards.

Input:  list of (standard_name, full_text) tuples.
Output: RegulatoryRequirementGraph (atoms + typed edges).

The agent sends the standard text to an LLM in overlapping chunks to
avoid truncating clause boundaries.  A second pass asks the LLM to
identify dependency and conflict edges between the extracted atoms.
"""
from __future__ import annotations

import json
import logging
from typing import List, Tuple

from ..models.clause_atom import (
    ClauseAtom, EdgeType, RRGEdge, RegulatoryRequirementGraph,
)
from ..utils.llm_client import LLMClient

log = logging.getLogger(__name__)

_CHUNK_CHARS = 6000   # characters per LLM call; 200-char overlap between chunks

_ATOM_SYSTEM = """\
You are a regulatory-text analyst for EU medical device software.
Covered standards: IEC 62304, ISO 14971, EU IVDR 2017/746, EN ISO 13485,
ISO 15189, MDCG 2019-11, MDCG 2020-1, MDCG 2021-6, MDCG 2021-24, MDCG 2022-2.
Given a segment of regulatory text, extract every clause atom: a minimal, independently testable assertion.
Output JSON: {"atoms": [{"id": str, "standard": str, "clause": str, "assertion": str, "testable": bool, "class_b_applicable": bool}]}
Use IDs of the form "<STANDARD_SHORT>-<clause_slug>-<keyword>", e.g. "IEC62304-5.5.2-nonzero-exit".
For MDCG documents use the guidance number as the standard short, e.g. "MDCG2022-2-validation-plan".
Do not repeat atoms already seen in prior chunks; emit only new ones."""

_EDGE_SYSTEM = """\
You are a regulatory compliance engineer.
Given a JSON list of clause atoms (id, assertion), identify dependency and conflict relationships.
Output JSON: {"edges": [{"source": str, "target": str, "type": "satisfies"|"depends_on"|"conflicts_with"}]}
Only emit edges explicitly justified by the standard text. Omit speculative edges."""


def _chunks(text: str, size: int = _CHUNK_CHARS) -> List[str]:
    out, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        out.append(text[start:end])
        start = end - 200
    return out


class RegParser:
    def __init__(self, client: LLMClient) -> None:
        self._client = client

    def parse(self, standards: List[Tuple[str, str]]) -> RegulatoryRequirementGraph:
        atoms: List[ClauseAtom] = []
        seen: set[str] = set()

        for std_name, text in standards:
            log.info("RegParser: parsing '%s' (%d chars)", std_name, len(text))
            for chunk in _chunks(text):
                prompt = f"Standard: {std_name}\n\nText segment:\n{chunk}"
                try:
                    result = self._client.chat_json(
                        [{"role": "user", "content": prompt}],
                        system=_ATOM_SYSTEM,
                    )
                except Exception:
                    log.exception("RegParser: LLM call failed for '%s'", std_name)
                    continue

                for raw in result.get("atoms", []):
                    atom_id = raw.get("id", "")
                    if not atom_id or atom_id in seen:
                        continue
                    seen.add(atom_id)
                    try:
                        atoms.append(ClauseAtom(
                            id=atom_id,
                            standard=raw.get("standard", std_name),
                            clause=raw.get("clause", ""),
                            assertion=raw.get("assertion", ""),
                            testable=bool(raw.get("testable", True)),
                            class_b_applicable=bool(raw.get("class_b_applicable", True)),
                        ))
                    except (KeyError, TypeError):
                        log.warning("RegParser: malformed atom: %s", raw)

        log.info("RegParser: extracted %d atoms", len(atoms))
        edges = self._extract_edges(atoms)
        return RegulatoryRequirementGraph(atoms=atoms, edges=edges)

    def _extract_edges(self, atoms: List[ClauseAtom]) -> List[RRGEdge]:
        if len(atoms) < 2:
            return []
        atom_list = json.dumps(
            [{"id": a.id, "assertion": a.assertion} for a in atoms], indent=2
        )
        try:
            result = self._client.chat_json(
                [{"role": "user", "content": atom_list}],
                system=_EDGE_SYSTEM,
            )
        except Exception:
            log.exception("RegParser: edge extraction failed")
            return []

        edges: List[RRGEdge] = []
        for raw in result.get("edges", []):
            try:
                edges.append(RRGEdge(
                    source_id=raw["source"],
                    target_id=raw["target"],
                    edge_type=EdgeType(raw["type"]),
                ))
            except (KeyError, ValueError):
                log.warning("RegParser: malformed edge: %s", raw)

        log.info("RegParser: extracted %d edges", len(edges))
        return edges
