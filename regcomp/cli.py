"""
REGCOMP command-line interface.

Usage:
    python -m regcomp \\
        --repo /path/to/tool \\
        --standard "IEC 62304"  /path/to/iec62304.txt \\
        --standard "ISO 14971"  /path/to/iso14971.txt \\
        [--build-cmd "make"] \\
        [--test-cmd  "make check"] \\
        [--max-iter 5] \\
        [--model gpt-4o] \\
        [--llm-base-url http://localhost:11434/v1]

Exit code: 0 if C_R ≥ θ, 1 otherwise.
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import List, Optional, Tuple

from .pipeline import RegcompConfig, RegcompPipeline


def _read_standard(name: str, path: str) -> Tuple[str, str]:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    return name, text


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="regcomp",
        description=(
            "Automated regulatory compliance analysis and risk-weighted "
            "test generation for clinical bioinformatics software."
        ),
    )
    parser.add_argument(
        "--repo", required=True, metavar="DIR",
        help="Path to the source repository to analyse.",
    )
    parser.add_argument(
        "--standard", nargs=2, metavar=("NAME", "FILE"),
        action="append", dest="standards", default=[],
        help=(
            "Regulatory standard: NAME and path to a plain-text file. "
            "Repeat for each standard (IEC 62304, ISO 14971, IVDR …)."
        ),
    )
    parser.add_argument(
        "--build-cmd", default="make",
        help="Shell command to build the tool (run inside --repo).",
    )
    parser.add_argument(
        "--test-cmd", default="make check",
        help="Shell command to run the test suite.",
    )
    parser.add_argument(
        "--lcov-cmd",
        default=(
            "make COVERAGE=1 check && "
            "lcov --capture --directory . --output-file coverage.info"
        ),
        help="Shell command to (re-)generate an LCOV coverage.info file.",
    )
    parser.add_argument(
        "--coverage-info", default="coverage.info",
        help="Path to the LCOV coverage.info file, relative to --repo.",
    )
    parser.add_argument(
        "--max-iter", type=int, default=5,
        help="Maximum patch-generate / verify iterations (default: 5).",
    )
    parser.add_argument(
        "--model", default="claude-sonnet-4-5",
        help=(
            "LLM model name (default: claude-sonnet-4-5). "
            "Any 'claude-*' model uses the Anthropic SDK (set ANTHROPIC_API_KEY). "
            "All other names use the OpenAI SDK (set OPENAI_API_KEY), "
            "or pass --llm-base-url for a local Ollama server."
        ),
    )
    parser.add_argument(
        "--llm-base-url", default=None,
        help=(
            "LLM API base URL. Not used for Claude models (Anthropic endpoint "
            "is fixed). For OpenAI-compatible servers (Ollama, Azure, etc.) set "
            "to e.g. http://localhost:11434/v1."
        ),
    )
    parser.add_argument(
        "--output-dir", default="regcomp-output",
        help="Output directory for artefacts, relative to --repo.",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="Enable DEBUG-level logging.",
    )

    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
        datefmt="%H:%M:%S",
    )

    if not args.standards:
        parser.error("At least one --standard NAME FILE is required.")

    standards = [_read_standard(name, path) for name, path in args.standards]

    cfg = RegcompConfig(
        repo_root=args.repo,
        standards=standards,
        build_cmd=args.build_cmd,
        test_cmd=args.test_cmd,
        lcov_cmd=args.lcov_cmd,
        coverage_info=args.coverage_info,
        max_iterations=args.max_iter,
        llm_model=args.model,
        llm_base_url=args.llm_base_url,
        output_dir=args.output_dir,
    )

    pipeline = RegcompPipeline(cfg)
    result   = pipeline.run()

    print()
    print("REGCOMP complete")
    print(f"  C_R      : {result.final_cr.cr:.3f}")
    print(f"  θ        : {result.final_cr.theta:.3f}")
    print(f"  Status   : {'PASS' if result.satisfied else 'FAIL'}")
    print(f"  Patches  : {len(result.accepted_patches)}")
    print(f"  C_R path : {' → '.join(f'{x:.2f}' for x in result.cr_history)}")
    print(f"  Artefacts: {Path(args.repo) / args.output_dir}/")

    return 0 if result.satisfied else 1


if __name__ == "__main__":
    sys.exit(main())
