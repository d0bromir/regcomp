"""
Verifier agent — apply patches, rebuild, run tests, re-compute C_R.

All patches are applied atomically.  If the build fails, any test
regresses, or C_R does not improve, every patch is rolled back and
the baseline C_R is returned.  Patches are never committed; they are
staged for human review.
"""
from __future__ import annotations

import logging
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

from ..models.coverage import CRResult
from ..models.hazard import HazardTable
from ..models.patch import Patch
from .coverage_analyser import CoverageAnalyser

log = logging.getLogger(__name__)

_APPLY_TIMEOUT  = 30    # seconds for `patch` command
_BUILD_TIMEOUT  = 600   # seconds for build
_TEST_TIMEOUT   = 600   # seconds for test suite
_LCOV_TIMEOUT   = 300   # seconds for coverage re-generation


class Verifier:
    def __init__(
        self,
        repo_root:     str | Path,
        build_cmd:     str,
        test_cmd:      str,
        lcov_cmd:      str,
        coverage_info: str | Path,
    ) -> None:
        self._root          = Path(repo_root)
        self._build_cmd     = build_cmd
        self._test_cmd      = test_cmd
        self._lcov_cmd      = lcov_cmd
        self._coverage_info = Path(coverage_info)
        self._analyser      = CoverageAnalyser()

    def verify(
        self,
        patches:     List[Patch],
        hazard_table: HazardTable,
        baseline_cr: CRResult,
    ) -> Tuple[CRResult, List[Patch]]:
        """
        Apply all patches; if C_R improves with no regressions, return
        (new_cr, accepted_patches).  Otherwise roll back and return
        (baseline_cr, []).
        """
        # Save originals and apply diffs.
        saved:    Dict[str, bytes] = {}
        applied:  List[Patch]     = []

        for patch in patches:
            if not patch.diff:
                applied.append(patch)   # test-only patch; no file change
                continue
            target = self._root / patch.target_file
            if not target.exists():
                log.warning("Verifier: target not found: %s", patch.target_file)
                continue
            saved[patch.target_file] = target.read_bytes()
            if self._apply_diff(patch.diff):
                applied.append(patch)
            else:
                log.warning("Verifier: patch application failed: %s", patch.target_file)
                target.write_bytes(saved[patch.target_file])

        if not applied:
            return baseline_cr, []

        # Rebuild and run tests.
        try:
            build_ok = self._run(self._build_cmd, _BUILD_TIMEOUT)
            test_ok  = self._run(self._test_cmd,  _TEST_TIMEOUT) if build_ok else False
        except Exception:
            log.exception("Verifier: build/test step raised")
            self._rollback(saved)
            return baseline_cr, []

        if not build_ok or not test_ok:
            log.warning("Verifier: regression — rolling back")
            self._rollback(saved)
            return baseline_cr, []

        # Re-generate coverage and compute new C_R.
        try:
            self._run(self._lcov_cmd, _LCOV_TIMEOUT)
            new_cr = self._analyser.analyse(self._coverage_info, hazard_table)
        except Exception:
            log.exception("Verifier: coverage re-computation failed")
            self._rollback(saved)
            return baseline_cr, []

        if new_cr.cr <= baseline_cr.cr:
            log.warning(
                "Verifier: C_R did not improve (%.3f → %.3f) — rolling back",
                baseline_cr.cr, new_cr.cr,
            )
            self._rollback(saved)
            return baseline_cr, []

        log.info("Verifier: C_R improved %.3f → %.3f", baseline_cr.cr, new_cr.cr)
        return new_cr, applied

    # ── private helpers ──────────────────────────────────────────────────

    def _apply_diff(self, diff: str) -> bool:
        try:
            proc = subprocess.run(
                ["patch", "-p1", "--batch"],
                input=diff.encode(),
                cwd=str(self._root),
                capture_output=True,
                timeout=_APPLY_TIMEOUT,
            )
            if proc.returncode != 0:
                log.debug("patch stderr: %s", proc.stderr.decode(errors="replace")[:300])
            return proc.returncode == 0
        except Exception:
            return False

    def _run(self, cmd: str, timeout: int) -> bool:
        try:
            proc = subprocess.run(
                cmd, shell=True,
                cwd=str(self._root),
                capture_output=True,
                timeout=timeout,
            )
            if proc.returncode != 0:
                log.warning(
                    "Verifier command failed (exit %d): %s\n%s",
                    proc.returncode, cmd,
                    proc.stderr.decode(errors="replace")[:500],
                )
            return proc.returncode == 0
        except subprocess.TimeoutExpired:
            log.warning("Verifier: command timed out (%ds): %s", timeout, cmd)
            return False

    def _rollback(self, saved: Dict[str, bytes]) -> None:
        for rel, content in saved.items():
            (self._root / rel).write_bytes(content)
        log.info("Verifier: rolled back %d file(s)", len(saved))
