"""
REGCOMP — automated regulatory compliance analysis for clinical bioinformatics.

Quick start:
    python -m regcomp --repo /path/to/tool \\
        --standard "IEC 62304" iec62304.txt \\
        --standard "ISO 14971" iso14971.txt
"""
from .pipeline import RegcompConfig, RegcompPipeline, RegcompResult
from .models   import (
    ClauseAtom, RegulatoryRequirementGraph,
    Hazard, HazardTable,
    CRResult, compute_cr,
    Patch, TestCase,
)

__version__ = "0.1.0"

__all__ = [
    "RegcompConfig", "RegcompPipeline", "RegcompResult",
    "ClauseAtom", "RegulatoryRequirementGraph",
    "Hazard", "HazardTable",
    "CRResult", "compute_cr",
    "Patch", "TestCase",
]
