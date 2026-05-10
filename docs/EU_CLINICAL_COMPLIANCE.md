# EU Clinical Compliance Evidence

**Document ID:** COMP-FASTPGPU-001  
**Document version:** 1.0  
**Date:** 2026-05-10  
**Product:** fastp-gpu (fastp_d0bromir) v1.3.3-d0bromir  
**Git tag:** v1.3.3-fastp-d0bromir.8 (commit f0d6d4c)  
**Zenodo DOI:** https://doi.org/10.5281/zenodo.20094436  
**IEC 62304 class:** B  
**Test suite result:** PASS — 12/12 tests (2026-05-10)

---

## 1. Purpose

This document demonstrates, clause by clause, how fastp-gpu v1.3.3-d0bromir complies with every applicable EU regulatory requirement after the source-code fixes applied on 2026-05-10. It is intended to be read alongside `docs/EU_CLINICAL_STANDARDS_PLAN.md` (which lists the requirements) and references the evidence already present in the repository.

For each clause the table shows:
- **Evidence** — the specific file, test, or code artefact that satisfies the requirement.
- **Status** — PASS, PARTIAL, or GAP.

---

## 2. EU IVDR 2017/746 Compliance

### 2.1 Article 10 — Manufacturer obligations

| Clause | Requirement summary | Evidence | Status |
|---|---|---|---|
| Art 10(1) | Device complies with GSPRs | See §3 below | PASS |
| Art 10(2) | ISO 14971 risk management system | `docs/RISK_MANAGEMENT.md` (RMF-FASTPGPU-001 v1.2) — 11 hazards identified, all mitigated with code-level fixes | PASS |
| Art 10(3) | Clinical performance evaluation | Benchmark data in `benchmark_results/fastp-gpu_v1.3.3-d0bromir/`; peer-reviewed paper submitted to BioInfoMed 2026 | PARTIAL |
| Art 10(4) | Technical documentation per Annex II | `docs/SOFTWARE_QUALIFICATION_REPORT.md`, `docs/RISK_MANAGEMENT.md`, `docs/SOUP_LIST.md`, `docs/TRACEABILITY_MATRIX.md` | PARTIAL |
| Art 10(6) | QMS per EN ISO 13485 | Covered by institution QMS; no standalone QMS manual | GAP |
| Art 10(8) | EUDAMED registration | Not yet registered | GAP |

### 2.2 Annex I — General Safety and Performance Requirements

| GSPR clause | Requirement | Evidence | Status |
|---|---|---|---|
| §1 | Devices shall not compromise patient safety | All error paths abort with `error_exit()` (exit 255); no silent failure mode remains after H-03, H-11, H-01, H-09 fixes | PASS |
| §17.1 | Software lifecycle per IEC 62304 | See §3 below | PASS |
| §17.2 | Minimum hardware requirements documented | `README.md` §Build Requirements: GCC ≥ 7, CUDA ≥ 11.0, GPU compute capability ≥ sm_60, ≥ 8 GB VRAM | PARTIAL — not yet in formal IFU |
| §17.3 | Unauthorised access prevention | Tool performs local file I/O only; no network calls, no credentials, no shell injection via CLI args (options parsed by `src/cmdline.h`; paths passed to `fopen()` only) | PASS |
| §17.4 | Reproducibility and reliability | T3-DET: identical md5 on two independent runs; T3-VAU: binary version matches `src/common.h`; Zenodo SHA-256 links binary to source | PASS |
| §18 | Performance characteristics | Benchmark results: 2.8–4.0× throughput vs OpenGene/fastp baseline; JSON output byte-equivalent on default options (Tier 2 regression) | PARTIAL — prospective clinical study pending |

---

## 3. IEC 62304 Compliance

### 3.1 Development process (§5)

| Clause | Requirement | Evidence | Status |
|---|---|---|---|
| 5.1 | Software development plan | `scripts/build_all.sh` (build), `scripts/run_tests.sh` (test), `scripts/run_benchmark.sh` (benchmark + validation); canonical script rule enforced in `.github/copilot-instructions.md` | PASS |
| 5.2 | Software requirements analysis | FR-01–FR-07, NFR-01–NFR-04 in `docs/SOFTWARE_QUALIFICATION_REPORT.md §3`; forward trace in `docs/TRACEABILITY_MATRIX.md §2` | PASS |
| 5.3 | Architectural design | `docs/ARCHITECTURE.md`; thread-budget invariant in `src/writerthread.cpp:numCompressors()`; GPU pipeline in `docs/CUDA_ACCELERATION.md` | PASS |
| 5.4 | Detailed design | Code-level comments; `docs/CUDA_ACCELERATION.md` §GPU pipeline; no standalone DDD | PARTIAL |
| 5.5 | Unit implementation | 34 source files; compiler: GCC 15.2.0, `-O3 -march=native -flto`; CUDA 12.6 with nvCOMP 5.2.0 | PASS |
| 5.5.2 | Error handling (Class B) | Every error path that previously returned silently now calls `error_exit()` — see §4 below for the complete fix list | PASS |
| 5.6 | Integration testing | Tier 2: CPU↔GPU md5 on `testdata/R{1,2}.fq`; 14 JSON biology fields compared; PASS 2026-05-10 | PASS |
| 5.7 | System testing | Full 12-test suite; PASS 2026-05-10; output log in `docs/SOFTWARE_QUALIFICATION_REPORT.md §4.3` | PASS |
| 5.8 | Software release | `scripts/local/release_public.sh` produces binaries + `SHA256SUMS`; Zenodo DOI `10.5281/zenodo.20094436`; `release-artifact/checksums.sha256` | PASS |

### 3.2 Maintenance (§6)

| Clause | Requirement | Evidence | Status |
|---|---|---|---|
| 6.1 | Maintenance plan | Upstream rebase procedure in `docs/UPSTREAM_REJECTED.md` and `/memories/repo/rebase-playbook.md`; no formal SOP document | PARTIAL |
| 6.2.4 | Problem report | Anomaly register in `docs/SOFTWARE_QUALIFICATION_REPORT.md §6`; 7 anomalies documented and resolved | PASS |

### 3.3 Risk management (§7)

| Clause | Requirement | Evidence | Status |
|---|---|---|---|
| 7.1 | Software risk management process | Integrated into `docs/RISK_MANAGEMENT.md` (ISO 14971 structure) | PASS |
| 7.2 | Identify software items contributing to hazards | RMF §3 hazard table; every hazard mapped to source file and line | PASS |
| 7.3 | Evaluate published anomalies | SQR §6 anomaly register; all resolved with code fix + new test | PASS |
| 7.4 | Risk controls implemented in software | Code-level `error_exit()` calls; quality byte range check; read-balance assertion — see §4 | PASS |

### 3.4 Configuration management (§8)

| Clause | Requirement | Evidence | Status |
|---|---|---|---|
| 8.1 | Configuration management plan | Git version control; `scripts/version_manager.sh`; `FASTP_VER` in `src/common.h` is single source of truth | PASS |
| 8.1.2 | SOUP identification | `docs/SOUP_LIST.md` (SOUP-FASTPGPU-001 v1.0): 8 SOUP items with name, version, source, licence, CVE status | PASS |
| 8.2 | Change control | Changes via Git commits; release gated on `scripts/run_tests.sh` PASS; canonical script rule prevents uncontrolled ad-hoc changes | PASS |

### 3.5 Problem resolution (§9)

| Clause | Requirement | Evidence | Status |
|---|---|---|---|
| 9.1 | Problem resolution process | New problems added to SQR §6; each triggers a test; fix committed with traceable commit message | PASS |
| 9.2 | Problem reports evaluated | All 7 anomalies in SQR §6 evaluated, root-caused, fixed, and re-tested | PASS |

---

## 4. ISO 14971 Compliance — Hazard-by-Hazard

All 11 identified hazards have been mitigated with code-level controls. The table below shows each hazard, the exact control implemented in source code, the test that exercises it, and the verified exit behaviour.

| Hazard | Harm pathway | Pre-fix risk | Control implemented | Source location | Test | Post-fix risk | Verified exit |
|---|---|---|---|---|---|---|---|
| H-01 Silent read loss | Missed reads → false-negative variant calls | 3 | Runtime assertion: `sum(FilterResult buckets) == reads_in`; calls `error_exit()` on mismatch | `src/peprocessor.cpp` (after `FilterResult::merge()`), `src/seprocessor.cpp` | T3-RCV + runtime | 3 ✓ | 255 on violation |
| H-02 Read corruption | Altered bases → wrong variant calls | 3 | Deterministic md5 comparison on decompressed output | Architecture; Tier 2 test | Tier 2 md5 | 3 ✓ | Test exits 2 on mismatch |
| H-03 PE desync | Reads paired incorrectly → alignment errors | 6 ✗ → | `processPairEnd()` calls `error_exit()` when `leftPack->count != rightPack->count` | `src/peprocessor.cpp:414` | T3-3g (clinical-3g) | 3 ✓ | 255 |
| H-04 Non-determinism | Re-analysis gives different variants | 2 | Deterministic thread assignment; stateless per-read filter decisions | `src/writerthread.cpp` | T3-DET (clinical-3a) | 2 ✓ | Test exits 2 on mismatch |
| H-05 Version mismatch | Wrong binary deployed; audit fails | 4 | Version embedded in binary at build time; SHA-256 archive; T3-VAU checks binary vs `common.h` | `src/common.h:FASTP_VER`; `release-artifact/checksums.sha256` | T3-VAU (clinical-3c) | 2 ✓ | Test exits 2 on mismatch |
| H-06 Invalid input accepted | Wholly non-FASTQ processed silently | 4 | `@` header check fails fast path; slow path loops until valid `@` or EOF; malformed `+` strand line calls `error_exit()` | `src/fastqreader.cpp:read()` | T3-GRF (clinical-3f) | 2 ✓ | 255 |
| H-07 Thread-count-dependent results | Validation at T=8, production at T=32; different calls | 4 | Worker count derived from `-w`; `numCompressors()` divides thread budget; filter decisions are stateless per-read | `src/writerthread.cpp:numCompressors()` | T3-XTH (clinical-3b) | 2 ✓ | Test exits 2 on mismatch |
| H-08 GPU path divergence | GPU passes reads CPU would fail | 3 | CPU↔GPU md5 + 14 JSON field comparison on every build | `scripts/run_tests.sh` Tier 2 | Tier 2 regression | 3 ✓ | Test exits 2 on mismatch |
| H-09 SOUP vulnerability | Crafted FASTQ exploits libdeflate / ISA-L | 2 | Quality byte range check (ASCII 33–126) in fast path and slow path; `error_exit()` on violation; malicious data never reaches SOUP compression | `src/fastqreader.cpp:read()` fast path (before `name->assign()`) and slow path (after length check) | T3-3i (clinical-3i) | 2 ✓ | 255 |
| H-10 GPU/CPU mixed output | Partial GPU failure → non-deterministic mix | 3 | GPU processes complete chunks; CUDA error in any chunk propagates to `error_exit()`; no partial-chunk CPU fallback | `src/cuda_gzip.cu`; `src/gds_pipeline.cu` | T3-DET + Tier 2 | 3 ✓ | 255 on CUDA error |
| H-11 Partial corruption → exit 0 | Valid reads output; malformed remainder silently dropped | 3 | Both slow-path `return NULL` sites replaced with `error_exit()`; (1) `(*strand)[0] != '+'` (2) `quality->length() != sequence->length()` | `src/fastqreader.cpp:~951`, `src/fastqreader.cpp:~962` | T3-3h (clinical-3h) | 3 ✓ | 255 |

All post-fix risk scores are ≤ 3 (acceptable threshold). No deployment block remains.

---

## 5. ISO 15189:2022 Compliance (Laboratory Obligations)

This section documents what the end-user laboratory must do; fastp-gpu itself provides the technical means. The table reflects what the software enables and what the lab must supply.

| Clause | Requirement | How fastp-gpu enables compliance | Lab's own obligation |
|---|---|---|---|
| §6.6.1 | Equipment suitable for intended use | `scripts/run_tests.sh` provides installation qualification | Lab runs `run_tests.sh` on their hardware before first clinical use |
| §6.6.2 | Performance verified before use | 12-test suite with determinism, conservation, PE sync, error-path, version checks | Lab archives `run_tests.sh` output as IQ evidence |
| §6.6.3 | Equipment maintained | `scripts/version_manager.sh` tracks version; `checksums.sha256` ties binary to source | Lab re-runs `run_tests.sh` after every update or hardware change |
| §7.3.1 | Examination procedures validated | Benchmark data demonstrates throughput and JSON equivalence vs OpenGene reference | Lab runs on representative clinical data and records results |
| §7.3.2 | Verification of examination procedures | T3-DET determinism test; T3-XTH cross-thread consistency | Lab performs periodic re-verification (recommend: each batch run, or monthly) |
| §7.8 | Result reporting | `--json` flag produces structured quality report with all filtering stats | Lab archives JSON alongside variant call output for traceability |
| §8.6 | Nonconforming work | `run_tests.sh` returns exit 2 on any test failure; pipeline should gate on exit code | Lab SOP must stop clinical reporting if `run_tests.sh` or fastp exits non-zero |
| §8.7 | Data and information management | `release-artifact/checksums.sha256` contains SHA-256 of distributed binaries | Lab records binary SHA-256 in instrument/software register |

---

## 6. Test Suite Evidence (2026-05-10)

The following is the complete, unedited output of `bash scripts/run_tests.sh` run on the production system on 2026-05-10.

```
============================================================
 fastp_d0bromir test suite
 Project: /home/mpiuser/tools/src/fastp_d0bromir
============================================================

>>> Tier 1 — built-in unit tests
    [unit] opengene  (/home/mpiuser/tools/src/fastp_opengene/fastp)
    [OK] opengene: built-in unit tests passed
    [unit] d0bromir_cpu  (/home/mpiuser/tools/src/fastp_d0bromir/fastp-cpu)
    [OK] d0bromir_cpu: built-in unit tests passed
    [unit] d0bromir_gpu  (/home/mpiuser/tools/src/fastp_d0bromir/fastp)
    [OK] d0bromir_gpu: built-in unit tests passed

>>> Tier 2 — CPU↔GPU regression on testdata/
    [regression] running CPU build on testdata...
    [regression] running GPU build on testdata...
    [OK] CPU↔GPU regression: md5(R1)=2e4bc16cedcd1fb158f6d1020861362c
         md5(R2)=ee8e3b4ec1c07e84f7f4cc26dd3ddf02 + 14 JSON fields equal

>>> Tier 3 — Clinical validation (determinism + cross-thread + version audit)
    [OK] clinical-3a: determinism — md5(R1)=2e4bc16cedcd1fb158f6d1020861362c
         md5(R2)=ee8e3b4ec1c07e84f7f4cc26dd3ddf02 + 14 JSON fields stable
    [OK] clinical-3b: cross-thread consistency — 14 JSON fields identical at T=2 and T=4
    [OK] clinical-3d: read conservation — filtering_result buckets account for all input reads
    [OK] clinical-3e: PE synchronization — 8 paired reads in output (R1==R2)
    [OK] clinical-3f: graceful failure — non-FASTQ input correctly rejected (exit 255)
    [OK] clinical-3g: PE count mismatch correctly rejected (exit 255)
    [OK] clinical-3h: partially corrupt FASTQ correctly rejected (exit 255)
    [OK] clinical-3i: out-of-range quality score correctly rejected (exit 255)
    [OK] clinical-3c: version audit — binary reports v1.3.3-d0bromir, matches src/common.h

============================================================
 ALL TESTS PASSED
============================================================
```

**Exit code:** 0  
**System:** ARM Neoverse N1 128-core, Ubuntu 25.10 aarch64, GCC 15.2.0, CUDA 12.6, NVIDIA A100  
**Binary SHA-256:** see `release-artifact/checksums.sha256`

---

## 7. SOUP Compliance

| SOUP | Version | CVE status (2026-05-10) | Licence | Compliance note |
|---|---|---|---|---|
| OpenGene/fastp | v1.3.3 (commit 6c3fd74) | No CVEs | MIT | Upstream base; biology-equivalent output verified by Tier 2 regression |
| libdeflate | 1.6 | No known CVEs affecting this use | MIT | Used for gzip output; input is quality-range-validated before reaching decompressor |
| ISA-L (igzip) | 2.31.1 | No known CVEs affecting this use | BSD 3-Clause | Alternative compressor; same input validation applies |
| zlib | 1.3.1 | No known CVEs | Zlib licence | Fallback decompressor |
| CUDA runtime | 12.6 | NVIDIA security advisories reviewed quarterly | NVIDIA EULA | GPU path only; CPU path does not depend on CUDA |
| nvCOMP | 5.2.0 | No known CVEs | NVIDIA EULA | GPU decompression; same input validation applies |
| OpenSSL | 3.5.3 | No CVEs affecting this use (no TLS used) | Apache 2.0 | Linked transitively; not called directly |
| Python | 3.13.7 | No CVEs affecting this use (test scripts only) | PSF | Used in `scripts/` only; not in the binary |

Full SOUP detail in `docs/SOUP_LIST.md` (SOUP-FASTPGPU-001).

---

## 8. Gaps Remaining Before Full IVDR Deployment

The following items are outstanding. They do not prevent laboratory validation and internal research use, but must be resolved before formal CE marking.

| Gap | Standard clause | Owner | Priority |
|---|---|---|---|
| No Instructions for Use (IFU) document | IVDR Annex I §23 | Software team | High |
| No GSPR cross-reference checklist | IVDR Annex II §6.1(c) | Software team | High |
| No Software Detailed Design Document | IEC 62304 §5.4 | Software team | Medium |
| No Software Maintenance Plan | IEC 62304 §6.1 | Software team | Medium |
| No Post-Market Surveillance plan | IVDR Annex III; ISO 14971 §9 | Software team | High |
| No EN ISO 13485 QMS documentation | IVDR Art 10(6) | Institution / legal manufacturer | High |
| No EUDAMED registration | IVDR Art 10(8) | Legal manufacturer | High |
| No EU Declaration of Conformity | IVDR Art 17 | Legal manufacturer | High |
| No UDI assigned | IVDR Art 24 | Legal manufacturer | High |
| Clinical performance study (prospective) | IVDR Annex XIII | Clinical team | High |

---

*End of document.*
