"""
HazardMapper agent — assign clause atoms to source-code execution paths.

For each testable, Class-B-applicable clause atom in the RRG, the agent:
  1. Sends a batch of CodePath objects (signature + context) to the LLM.
  2. The LLM identifies which paths can trigger a violation of the atom.
  3. One Hazard is created per atom that has at least one matched path.

The LLM also assigns severity and probability scores (ISO 14971 1–3 scale).
"""
from __future__ import annotations

import json
import logging
from typing import List, Optional, Tuple

from ..models.clause_atom import ClauseAtom, RegulatoryRequirementGraph
from ..models.hazard import Hazard, HazardTable, PathAssignment
from ..utils.ast_tools import CodePath
from ..utils.llm_client import LLMClient

log = logging.getLogger(__name__)

_PATHS_PER_CALL = 40   # max code paths sent per LLM call

_SYSTEM = """\
You are a medical device software risk analyst (ISO 14971, IEC 62304 Class B,
EU IVDR 2017/746, EN ISO 13485, ISO 15189, MDCG 2019-11, MDCG 2020-1,
MDCG 2021-6, MDCG 2021-24, MDCG 2022-2).
Given one regulatory clause assertion and a list of code paths (function signatures + context),
identify which paths can trigger a violation of that assertion.
Output JSON:
{
  "hazard_description": str,       // concise failure-mode description
  "severity":           int,       // 1=negligible, 2=moderate, 3=critical
  "probability":        int,       // 1=remote, 2=possible, 3=likely
  "path_ids":           [str, ...] // subset of the provided path_ids; empty if none match
}
Only include path_ids from the provided list. Be conservative: prefer false negatives to false positives."""


class HazardMapper:
    def __init__(self, client: LLMClient) -> None:
        self._client = client

    def map(
        self,
        rrg: RegulatoryRequirementGraph,
        code_paths: List[CodePath],
    ) -> HazardTable:
        hazards:     List[Hazard]         = []
        assignments: List[PathAssignment] = []
        counter = 0

        testable = [
            a for a in rrg.atoms if a.testable and a.class_b_applicable
        ]
        log.info(
            "HazardMapper: mapping %d atoms across %d paths",
            len(testable), len(code_paths),
        )

        chunks = [
            code_paths[i:i + _PATHS_PER_CALL]
            for i in range(0, len(code_paths), _PATHS_PER_CALL)
        ]

        for atom in testable:
            all_matched: List[Tuple[str, CodePath]] = []
            h_desc  = atom.assertion
            h_sev   = 2
            h_prob  = 2
            got_meta = False

            for chunk in chunks:
                path_summary = json.dumps(
                    [{"path_id": p.path_id, "signature": p.signature,
                      "context": p.context} for p in chunk],
                    indent=2,
                )
                prompt = (
                    f"Clause: {atom.standard} {atom.clause}\n"
                    f"Assertion: {atom.assertion}\n\n"
                    f"Code paths:\n{path_summary}"
                )
                try:
                    result = self._client.chat_json(
                        [{"role": "user", "content": prompt}],
                        system=_SYSTEM,
                    )
                except Exception:
                    log.exception("HazardMapper: LLM call failed for atom %s", atom.id)
                    continue

                matched = result.get("path_ids", [])
                if matched and not got_meta:
                    h_desc  = result.get("hazard_description", atom.assertion)
                    h_sev   = max(1, min(3, int(result.get("severity",   2))))
                    h_prob  = max(1, min(3, int(result.get("probability", 2))))
                    got_meta = True

                path_map = {p.path_id: p for p in chunk}
                for pid in matched:
                    cp = path_map.get(pid)
                    if cp is not None:
                        all_matched.append((pid, cp))

            if not all_matched:
                continue

            counter += 1
            hid = f"H-{counter:02d}"
            hazards.append(Hazard(id=hid, description=h_desc,
                                  severity=h_sev, probability=h_prob))
            for pid, cp in all_matched:
                assignments.append(PathAssignment(
                    hazard_id=hid, file=cp.file,
                    line_start=cp.line_start, line_end=cp.line_end,
                    path_id=pid,
                ))

        log.info("HazardMapper: %d hazards, %d path assignments",
                 len(hazards), len(assignments))
        return HazardTable(hazards=hazards, assignments=assignments)
