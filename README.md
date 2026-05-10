# REGCOMP

**REGCOMP** is a multi-agent system for automated regulatory compliance analysis
and risk-weighted test generation in clinical bioinformatics software.

It constructs a formal regulatory requirement graph from EU IVDR and harmonised
standards (IEC 62304, ISO 14971, EN ISO 13485), maps hazards to requirements, and
generates patches and tests to close coverage gaps. The five-agent pipeline is
evaluated against three open-source NGS tools; the primary case study is
[fastp-gpu](https://github.com/d0bromir/fastp-gpu) v1.3.3-d0bromir.

The methodology and results are described in:

> D0bromir. *REGCOMP: Multi-Agent Regulatory Compliance Analysis for Clinical
> Bioinformatics Software.* BioInfoMed 2026.  
> Paper: [`docs/REGCOMP_PAPER_BIOINFOMED.pdf`](docs/REGCOMP_PAPER_BIOINFOMED.pdf)

---

## Installation

```bash
pip install -r regcomp/requirements.txt
```

## Usage

```bash
python -m regcomp.cli --target /path/to/source --standards ivdr,iec62304 --backend claude
```

See the [Usage Guide appendix](docs/REGCOMP_PAPER_BIOINFOMED.pdf) in the paper for
full CLI reference and backend configuration.

## Build the paper

```bash
./build_paper.sh
# PDF written to docs/REGCOMP_PAPER_BIOINFOMED.pdf
```

Requires a LaTeX distribution with `xelatex` (or `lualatex`/`pdflatex`):

```bash
sudo apt-get install texlive-xetex texlive-latex-extra
```

## Repository layout

```
regcomp/          Python package (agents, models, utils, pipeline, CLI)
docs/             Paper .tex + .pdf, EU IVD standards reference
build_paper.sh    LaTeX build script
```

## Standards reference

[`docs/EU_IVD_STANDARDS_REFERENCE.md`](docs/EU_IVD_STANDARDS_REFERENCE.md)
lists the applicable EU IVDR and harmonised standards with key clauses and
official sources.

## License

See [LICENSE](LICENSE) — same as fastp-gpu (MIT).
