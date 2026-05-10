"""
PatchGen agent — generate candidate patches and tests for uncovered
high-risk execution paths.

For each uncovered path with S×P ≥ 4, the agent reads the source
context and asks the LLM for a minimal unified-diff patch plus a test
that exercises the patched control.  Patches are returned unstaged for
human review; the Verifier applies them and checks for regressions.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import List

from ..models.coverage import CRResult
from ..models.hazard import HazardTable
from ..models.patch import Patch, TestCase
from ..utils.llm_client import LLMClient

log = logging.getLogger(__name__)

_CONTEXT_LINES = 30
_MIN_RISK_SCORE = 4   # only generate patches for paths with S×P ≥ this

_SYSTEM = """\
You are an IEC 62304 Class B software engineer specialising in safety controls.
Given a hazard description, its ISO 14971 risk scores, and the source-code context
around the uncovered path, generate:
1. A minimal unified-diff patch that adds the required safety control
   (e.g., non-zero exit on error, range check, conservation assertion).
2. A test case that exercises the patched path and verifies the control fires correctly.
Output JSON:
{
  "diff":      str,   // unified diff; empty string if no code change is needed
  "rationale": str,   // one sentence for the qualification report
  "test": {
    "name":     str,
    "language": str,  // "cpp", "python", or "bash"
    "content":  str   // full test function or script
  }
}
Be minimal: make the smallest change that satisfies the clause assertion.
Do not refactor surrounding code."""


def _read_context(file: str, line_start: int, line_end: int, root: Path) -> str:
    full = root / file
    if not full.exists():
        return f"(file not found: {file})"
    lines = full.read_text(encoding="utf-8", errors="replace").splitlines()
    lo = max(0, line_start - _CONTEXT_LINES - 1)
    hi = min(len(lines), line_end + _CONTEXT_LINES)
    numbered = [f"{i + 1:5d}  {l}" for i, l in enumerate(lines[lo:hi], start=lo)]
    return "\n".join(numbered)


class PatchGen:
    def __init__(self, client: LLMClient, repo_root: str | Path) -> None:
        self._client   = client
        self._repo_root = Path(repo_root)

    def generate(
        self,
        hazard_table: HazardTable,
        cr_result: CRResult,
    ) -> List[Patch]:
        patches: List[Patch] = []

        for pid in cr_result.uncovered_high_risk:
            hazards = hazard_table.hazards_for_path(pid)
            if not hazards:
                continue
            # Drive the patch from the highest-risk hazard.
            hazard = max(hazards, key=lambda h: h.risk_score)
            if hazard.risk_score < _MIN_RISK_SCORE:
                continue

            assignments = hazard_table.paths_for_hazard(hazard.id)
            assignment  = next((a for a in assignments if a.path_id == pid), None)
            if assignment is None:
                continue

            context = _read_context(
                assignment.file, assignment.line_start, assignment.line_end,
                self._repo_root,
            )
            prompt = (
                f"Hazard: {hazard.id} — {hazard.description}\n"
                f"Severity={hazard.severity}, Probability={hazard.probability}, "
                f"Risk score={hazard.risk_score}\n"
                f"File: {assignment.file}  "
                f"(lines {assignment.line_start}–{assignment.line_end})\n\n"
                f"Source context:\n{context}"
            )
            try:
                result = self._client.chat_json(
                    [{"role": "user", "content": prompt}],
                    system=_SYSTEM,
                )
            except Exception:
                log.exception("PatchGen: LLM call failed for path %s", pid)
                continue

            raw_test = result.get("test", {})
            test = TestCase(
                name=raw_test.get("name", f"test_{pid.replace('/', '_').replace(':', '_')}"),
                language=raw_test.get("language", "bash"),
                content=raw_test.get("content", ""),
                hazard_id=hazard.id,
                path_id=pid,
            )
            patches.append(Patch(
                target_file=assignment.file,
                diff=result.get("diff", ""),
                hazard_id=hazard.id,
                rationale=result.get("rationale", ""),
                tests=[test],
            ))
            log.info("PatchGen: candidate patch for %s (hazard %s)", pid, hazard.id)

        return patches
