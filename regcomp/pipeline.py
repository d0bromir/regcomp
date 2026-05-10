"""
REGCOMP pipeline — implements Algorithm 1 from the paper.

Phase 1 (once per tool version):
  RegParser    → RegulatoryRequirementGraph
  StaticAnalysis + HazardMapper → HazardTable

Phase 2 (iterate k = 1 … K):
  CoverageAnalyser → C_R
  if C_R ≥ θ: stop
  PatchGen → candidate patches
  Verifier → apply, test, re-compute C_R; roll back on regression

All intermediate artefacts are written to output_dir as JSON.
Final Markdown artefacts (risk management file, traceability matrix)
are generated from the RRG and HazardTable.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

from .agents.coverage_analyser import CoverageAnalyser
from .agents.hazard_mapper     import HazardMapper
from .agents.patch_gen         import PatchGen
from .agents.reg_parser        import RegParser
from .agents.verifier          import Verifier
from .models.clause_atom       import RegulatoryRequirementGraph
from .models.coverage          import CRResult
from .models.hazard            import HazardTable
from .models.patch             import Patch
from .utils.ast_tools          import extract_cpp_paths, extract_python_paths
from .utils.llm_client         import LLMClient

log = logging.getLogger(__name__)


@dataclass
class RegcompConfig:
    repo_root:     str
    standards:     List[Tuple[str, str]]   # (standard_name, full_text)
    build_cmd:     str = "make"
    test_cmd:      str = "make check"
    lcov_cmd:      str = (
        "make COVERAGE=1 check && "
        "lcov --capture --directory . --output-file coverage.info"
    )
    coverage_info: str = "coverage.info"
    max_iterations: int = 5
    llm_model:     str = "claude-sonnet-4-5"
    llm_base_url:  Optional[str] = None
    output_dir:    str = "regcomp-output"


@dataclass
class RegcompResult:
    rrg:              RegulatoryRequirementGraph
    hazard_table:     HazardTable
    cr_history:       List[float]
    final_cr:         CRResult
    accepted_patches: List[Patch]
    satisfied:        bool


class RegcompPipeline:
    def __init__(self, cfg: RegcompConfig) -> None:
        self._cfg = cfg
        client = LLMClient(model=cfg.llm_model, base_url=cfg.llm_base_url)
        self._reg_parser       = RegParser(client)
        self._hazard_mapper    = HazardMapper(client)
        self._coverage_analyser = CoverageAnalyser()
        self._patch_gen        = PatchGen(client, cfg.repo_root)
        self._verifier         = Verifier(
            repo_root=cfg.repo_root,
            build_cmd=cfg.build_cmd,
            test_cmd=cfg.test_cmd,
            lcov_cmd=cfg.lcov_cmd,
            coverage_info=Path(cfg.repo_root) / cfg.coverage_info,
        )
        self._out = Path(cfg.repo_root) / cfg.output_dir
        self._out.mkdir(parents=True, exist_ok=True)

    def run(self) -> RegcompResult:
        cfg = self._cfg

        # ── Phase 1: build RRG and HazardTable ───────────────────────────
        log.info("Phase 1: parsing %d standard(s)", len(cfg.standards))
        rrg = self._reg_parser.parse(cfg.standards)
        rrg.save(self._out / "rrg.json")

        log.info("Phase 1: extracting code paths from %s", cfg.repo_root)
        code_paths = (
            extract_cpp_paths(cfg.repo_root) +
            extract_python_paths(cfg.repo_root)
        )
        log.info("Phase 1: %d code paths found", len(code_paths))

        hazard_table = self._hazard_mapper.map(rrg, code_paths)
        hazard_table.save(self._out / "hazard_table.json")

        # ── Phase 2: iterative coverage improvement loop ─────────────────
        cr = self._coverage_analyser.analyse(
            Path(cfg.repo_root) / cfg.coverage_info, hazard_table
        )
        cr_history:   List[float] = [cr.cr]
        all_patches:  List[Patch] = []

        for k in range(1, cfg.max_iterations + 1):
            log.info("Phase 2 iteration %d/%d: %s", k, cfg.max_iterations, cr)
            if cr.satisfied:
                log.info("C_R threshold satisfied — stopping early at iteration %d", k)
                break

            patches = self._patch_gen.generate(hazard_table, cr)
            if not patches:
                log.info("PatchGen: no patches generated — stopping")
                break

            cr, accepted = self._verifier.verify(patches, hazard_table, cr)
            all_patches.extend(accepted)
            cr_history.append(cr.cr)
            self._save_patches(k, accepted)

        self._save(
            "final_cr.json",
            {
                "cr": cr.cr, "theta": cr.theta, "satisfied": cr.satisfied,
                "per_hazard": cr.per_hazard,
                "uncovered_high_risk": cr.uncovered_high_risk,
                "cr_history": cr_history,
            },
        )
        self._generate_artefacts(rrg, hazard_table, cr)

        return RegcompResult(
            rrg=rrg,
            hazard_table=hazard_table,
            cr_history=cr_history,
            final_cr=cr,
            accepted_patches=all_patches,
            satisfied=cr.satisfied,
        )

    # ── private helpers ──────────────────────────────────────────────────

    def _save(self, filename: str, data: object) -> None:
        path = self._out / filename
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        log.debug("Saved %s", path)

    def _save_patches(self, iteration: int, patches: List[Patch]) -> None:
        self._save(
            f"patches_iter{iteration}.json",
            [
                {
                    "target_file": p.target_file,
                    "hazard_id":   p.hazard_id,
                    "rationale":   p.rationale,
                    "diff":        p.diff,
                    "tests":       [
                        {"name": t.name, "language": t.language,
                         "content": t.content, "hazard_id": t.hazard_id}
                        for t in p.tests
                    ],
                }
                for p in patches
            ],
        )

    def _generate_artefacts(
        self,
        rrg: RegulatoryRequirementGraph,
        hazard_table: HazardTable,
        cr: CRResult,
    ) -> None:
        _write_rmf(rrg, hazard_table, cr, self._out / "RISK_MANAGEMENT.md")
        _write_rtm(rrg, hazard_table,     self._out / "TRACEABILITY_MATRIX.md")
        _write_validation_plan(rrg,       self._out / "VALIDATION_PLAN.md")
        _write_change_assessment(rrg,     self._out / "CHANGE_ASSESSMENT.md")
        log.info("Artefacts written to %s", self._out)


# ── Markdown artefact generators ─────────────────────────────────────────────

def _write_rmf(
    rrg: RegulatoryRequirementGraph,
    ht: HazardTable,
    cr: CRResult,
    out: Path,
) -> None:
    rows = [
        "# Risk Management File (generated by REGCOMP)\n",
        "| ID | Description | S | P | Score | C_R coverage | Acceptable |",
        "|---|---|---|---|---|---|---|",
    ]
    for h in ht.hazards:
        ph  = cr.per_hazard.get(h.id, 0.0)
        ok  = "YES" if (h.acceptable and ph > 0.0) else "REVIEW"
        rows.append(
            f"| {h.id} | {h.description} | {h.severity} | {h.probability} "
            f"| {h.risk_score} | {ph:.0%} | {ok} |"
        )
    rows += [
        "",
        f"**Overall C_R:** {cr.cr:.3f} &nbsp; "
        f"**Threshold θ:** {cr.theta:.3f} &nbsp; "
        f"**Status:** {'PASS' if cr.satisfied else 'FAIL'}",
        "",
        "*Generated by REGCOMP. Requires qualified-person review before use "
        "in a regulated quality management system.*",
    ]
    out.write_text("\n".join(rows), encoding="utf-8")


def _write_rtm(
    rrg: RegulatoryRequirementGraph,
    ht: HazardTable,
    out: Path,
) -> None:
    rows = [
        "# Regulatory Traceability Matrix (generated by REGCOMP)\n",
        "| Atom ID | Standard | Clause | Assertion | Testable |",
        "|---|---|---|---|---|",
    ]
    for atom in rrg.atoms:
        assertion_short = atom.assertion[:80] + ("…" if len(atom.assertion) > 80 else "")
        rows.append(
            f"| {atom.id} | {atom.standard} | {atom.clause} "
            f"| {assertion_short} | {'Y' if atom.testable else 'N'} |"
        )
    rows += [
        "",
        "*Generated by REGCOMP. Requires qualified-person review before use "
        "in a regulated quality management system.*",
    ]
    out.write_text("\n".join(rows), encoding="utf-8")


def _write_validation_plan(
    rrg: RegulatoryRequirementGraph,
    out: Path,
) -> None:
    """MDCG 2022-2 validation plan scaffold.

    Covers: validation plan, test protocol references, SOUP assessment
    placeholders, and regression-testing statement.  A qualified person must
    complete the acceptance-criteria column before use in a QMS.
    """
    # Gather SOUP atoms: EN ISO 13485 §7.3 and MDCG 2022-2 SOUP obligations
    soup_atoms = [
        a for a in rrg.atoms
        if "soup" in a.assertion.lower() or "third-party" in a.assertion.lower()
        or "13485" in a.standard or "2022-2" in a.standard
    ]

    rows = [
        "# Software Validation Plan (generated by REGCOMP)\n",
        "**Standard:** MDCG 2022-2 — General Principles of Software Validation\n",
        "## 1. Scope and intended use",
        "*(Complete: intended clinical use, user population, operating environment.)*\n",
        "## 2. Validation approach",
        "Validation demonstrates fitness for intended use beyond correct build "
        "(verification). Evidence includes: analytical performance equivalence "
        "against the reference tool, determinism across repeated runs, and "
        "cross-environment consistency per MDCG 2020-1 §3.\n",
        "## 3. Test protocol references",
        "| Test ID | Description | Acceptance criterion | Result |",
        "|---|---|---|---|",
        "| VP-01 | Output equivalence vs reference tool | Byte-identical FASTQ on reference dataset | — |",
        "| VP-02 | Determinism (10 repeated runs, fixed seed) | Identical output checksums | — |",
        "| VP-03 | Binary integrity check (SHA-256) | Matches published checksum | — |",
        "| VP-04 | Non-zero exit on malformed input | Exit code ≠ 0; no output written | — |",
        "",
        "*(Add rows for each test case generated by REGCOMP PatchGen.)*\n",
        "## 4. Traceability",
        "Every test above traces to a requirement in the Regulatory Traceability "
        "Matrix (`TRACEABILITY_MATRIX.md`) and to a hazard in the Risk Management "
        "File (`RISK_MANAGEMENT.md`). Gaps are non-conformances under MDCG 2022-2 §4.\n",
        "## 5. SOUP assessment",
    ]

    if soup_atoms:
        rows += [
            "| SOUP item | Version | Licence | CVE assessment | Fitness for purpose |",
            "|---|---|---|---|---|",
        ]
        for atom in soup_atoms:
            rows.append(f"| *(from {atom.standard} {atom.clause})* | — | — | pending | pending |")
    else:
        rows.append(
            "*(No SOUP-specific atoms extracted. Manually list all third-party "
            "libraries with version, licence, and CVE assessment.)*"
        )

    rows += [
        "",
        "## 6. Regression testing",
        "Any change to the software requires re-running all VP-* tests before "
        "release (MDCG 2022-2 §5). Regression failures block release.\n",
        "## 7. Significant-change assessment",
        "See `CHANGE_ASSESSMENT.md` for the MDCG 2021-6 significant-change "
        "determination for the current release.\n",
        "*Generated by REGCOMP. Requires qualified-person review before use "
        "in a regulated quality management system.*",
    ]
    out.write_text("\n".join(rows), encoding="utf-8")


def _write_change_assessment(
    rrg: RegulatoryRequirementGraph,
    out: Path,
) -> None:
    """MDCG 2021-6 significant-change assessment scaffold.

    Lists the MDCG 2021-6 criteria and the atoms whose clauses require a
    per-release determination.  A qualified person must complete the
    Yes/No column and sign off before release.
    """
    # Atoms from MDCG 2021-6 (if the standard was passed in)
    change_atoms = [
        a for a in rrg.atoms if "2021-6" in a.standard or "2021_6" in a.id
    ]

    rows = [
        "# Significant-Change Assessment (generated by REGCOMP)\n",
        "**Standard:** MDCG 2021-6 — Guidance on Significant Changes (IVDR Art. 110)\n",
        "Assess each criterion below for the current release relative to the "
        "previous release. A 'Yes' to any criterion resets the IVDR transitional "
        "clock and requires immediate compliance review.\n",
        "| # | Criterion | Applies? | Evidence / justification |",
        "|---|---|---|---|",
        "| 1 | Change to the intended purpose | — | — |",
        "| 2 | Change to performance characteristics affecting safety or clinical results | — | — |",
        "| 3 | Change to the technological principle of operation | — | — |",
        "| 4 | Change that alters the benefit-risk profile | — | — |",
        "| 5 | Bug fix that improves safety without changing intended purpose | N/A (not significant) | — |",
        "| 6 | Performance improvement not altering clinical output (e.g. GPU acceleration) | N/A (not significant) | — |",
        "| 7 | Documentation update only | N/A (not significant) | — |",
        "",
    ]

    if change_atoms:
        rows += [
            "## Atoms from MDCG 2021-6 extracted by RegParser\n",
            "| Atom ID | Clause | Assertion |",
            "|---|---|---|",
        ]
        for atom in change_atoms:
            rows.append(f"| {atom.id} | {atom.clause} | {atom.assertion[:80]} |")
        rows.append("")

    rows += [
        "## Determination",
        "*(Complete: state whether any criterion above is met, cite the diff "
        "or change log, and record the qualified person's name and date.)*\n",
        "*Generated by REGCOMP. Requires qualified-person review before use "
        "in a regulated quality management system.*",
    ]
    out.write_text("\n".join(rows), encoding="utf-8")
