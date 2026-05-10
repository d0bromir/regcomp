"""
CoverageAnalyser agent — deterministic, no LLM.

Reads an LCOV .info file and a HazardTable, computes C_R.
"""
from __future__ import annotations

import logging
from pathlib import Path

from ..models.coverage import CRResult, compute_cr
from ..models.hazard import HazardTable
from ..utils.lcov_parser import parse_lcov

log = logging.getLogger(__name__)


class CoverageAnalyser:
    def analyse(self, lcov_path: str | Path, hazard_table: HazardTable) -> CRResult:
        log.info("CoverageAnalyser: reading %s", lcov_path)
        path_coverage = parse_lcov(lcov_path)
        result = compute_cr(path_coverage, hazard_table)
        log.info("CoverageAnalyser: %s", result)
        return result
