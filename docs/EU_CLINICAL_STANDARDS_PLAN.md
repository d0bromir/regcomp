# EU Clinical Use — fastp-gpu Implementation Plan

**Document ID:** PLAN-FASTPGPU-001  
**Document version:** 1.1  
**Date:** 2026-05-10  
**Product:** fastp-gpu (fastp_d0bromir) v1.3.3-d0bromir  
**Intended regulatory pathway:** EU IVDR 2017/746, IEC 62304 Class B

---

## 1. Scope

This document applies the EU IVD regulatory framework to fastp-gpu specifically. For each standard it states:

- the specific clauses that apply to fastp-gpu,
- a concrete implementation step and its current status,
- gaps that must be resolved before regulated clinical deployment.

Items are marked **DONE**, **PARTIAL**, or **GAP** based on the state of the repository as of 2026-05-10.

For a standard-agnostic reference covering the full regulatory hierarchy, each standard's role, key article numbers, and what is not applicable, see [EU_IVD_STANDARDS_REFERENCE.md](EU_IVD_STANDARDS_REFERENCE.md) (REF-IVDSW-001).

---

## 2. Regulatory Framework Overview

The EU IVD regulatory framework is described in full, standard by standard, in [EU_IVD_STANDARDS_REFERENCE.md](EU_IVD_STANDARDS_REFERENCE.md). The table below summarises which standards apply to fastp-gpu and why; consult the reference document for clause-level detail, official URLs, and applicability reasoning.

| Standard | Role for fastp-gpu | Reference |
|---|---|---|
| EU IVDR 2017/746 | Primary legal obligation; fastp-gpu qualifies as IVD software under MDCG 2019-11 qualification algorithm (feeds variant calling that informs treatment) | IVDR Art 2(2), Art 10, Annex I §17, Annex VIII Rule 7 |
| IEC 62304:2006+AMD1:2015 | Software lifecycle; Class B applies (pipeline errors can indirectly affect diagnosis) | §5 development, §5.5.2 error handling, §6 maintenance, §7 risk, §8 config, §9 problem resolution |
| ISO 14971:2019 | Risk management; 11 hazards identified; all mitigated with code-level fixes as of 2026-05-10 | §5 hazard analysis, §6 risk controls, §9 post-production |
| ISO 15189:2022 | End-user laboratory obligation; fastp-gpu must supply a runnable validation suite and published checksums | §6.6 equipment, §7.3 validation, §7.8 reporting, §8.6 nonconforming work |
| EN ISO 13485:2016+A11:2021 | QMS; expected by Notified Bodies for CE marking | §7.3 design and development, §8.3 nonconforming product, §8.5 CAPA |
| MDCG 2019-11 | Qualification and classification guidance | Confirms IVD MD status; Class B rationale |
| MDCG 2020-1 | Clinical evidence requirements | Scientific validity + analytical performance + clinical performance |
| MDCG 2022-2 | Software validation documentation | Validation plan, test protocol, traceability, SOUP validation rationale |
| MDCG 2021-6 | Significant change assessment required on every release | Rebase and bug-fix releases must be assessed; log in RMF |
| MDCG 2021-24 | UDI labelling for software | UDI-DI and UDI-PI required before CE marking |

**Not applicable:** EU MDR 2017/745, EU AI Act 2024/1689 (rule-based algorithms only), FDA 21 CFR, HIPAA, IEC 60601. See [EU_IVD_STANDARDS_REFERENCE.md §3](EU_IVD_STANDARDS_REFERENCE.md) for full rationale.

---

## 3. EU IVDR 2017/746

### 3.1 Does IVDR apply?

Under MDCG 2019-11, software is an IVD medical device if it is intended to analyse in-vitro data to make a medical decision. fastp-gpu preprocesses sequencing reads for downstream variant calling; it is part of the IVD analytical pipeline and should be treated as IVD software even though it does not produce a final clinical result directly.

**Classification:** IVDR Annex VIII Rule 7 — general rule for IVD software. Given that pipeline failures can affect diagnosis of genetic diseases and cancer, **Class B** under IEC 62304 is the minimum.

### 3.2 Article 10 — Obligations of manufacturers

| Clause | Requirement | Implementation step | Status |
|---|---|---|---|
| Art 10(1) | Devices comply with GSPRs (Annex I) throughout their lifecycle | Maintain SQR, RMF, RTM; re-run full test suite on every release | DONE |
| Art 10(2) | Risk management system per ISO 14971 | Risk Management File (RMF-FASTPGPU-001) with ISO 14971 structure | DONE |
| Art 10(3) | Clinical evaluation per Annex XIII | Benchmark data + peer-reviewed publication constitutes performance evidence | PARTIAL — publication submitted, not yet accepted |
| Art 10(4) | Technical documentation per Annex II | SQR + RMF + SOUP list + RTM + publication form the core TD | PARTIAL — full TD requires UDI, labelling, Declaration of Conformity |
| Art 10(6) | Establish, implement, maintain a QMS (EN ISO 13485) | No formal QMS exists — see §3.3 | GAP |
| Art 10(8) | Register the device in EUDAMED | Requires legal manufacturer registration | GAP |
| Art 10(11) | Cooperate with competent authorities | Covered by open-source licence; no formal CA agreement | GAP |
| Art 10(13) | Authorised Representative in EU if manufacturer is outside EU | Not applicable if lab is EU-based; applicable if deployed from non-EU institution | CONDITIONAL |

### 3.3 EN ISO 13485 Quality Management System

A full QMS is a Notified Body expectation for Class B and above. For an academic / open-source tool, the practical minimum is:

**Implementation steps:**
1. Designate a named responsible person (equivalent to QMS Management Representative).
2. Document the software development and release process (covered by `scripts/build_all.sh`, `scripts/run_benchmark.sh`, `scripts/run_tests.sh`).
3. Establish a document control procedure: version-controlled docs in this repo constitute the document control system.
4. Establish a change-control procedure: any change to source, scripts, or certification docs must be committed to the work repo; release only after `scripts/run_tests.sh` passes.
5. Establish a CAPA (Corrective and Preventive Action) register: new anomalies go in `docs/SOFTWARE_QUALIFICATION_REPORT.md §6`; fixes trigger a new test.

**GAP:** No formal signed QMS manual exists. For regulated deployment, the institution's QMS must cover this tool.

### 3.4 Annex I — General Safety and Performance Requirements (GSPRs)

| GSPR | Requirement | Implementation step | Status |
|---|---|---|---|
| §1 | Devices shall not compromise patient safety | Error paths call `error_exit()` and fail loudly; no silent corruption | DONE |
| §17.1 | Software shall be developed per state-of-the-art lifecycle | IEC 62304 lifecycle documented in SQR | DONE |
| §17.2 | Minimum hardware and network requirements documented | `README.md` build requirements; GPU VRAM and compute capability specified | PARTIAL — formal labelling not yet produced |
| §17.3 | Software shall be designed to prevent unauthorised access | Tool reads/writes local files only; no network calls; no credentials | DONE |
| §17.4 | Reproducibility and reliability | Determinism test T3-DET; version audit T3-VAU; Zenodo archive | DONE |
| §18 | Performance characteristics validated | Benchmark data in `benchmark_results/`; throughput and accuracy vs reference | PARTIAL — publication pending acceptance |

### 3.5 Annex II — Technical Documentation

A complete Technical Documentation file must contain:

| Section | Content | Status |
|---|---|---|
| Device description and specification | Intended use, operating environment, principle of operation | PARTIAL — in `README.md` and SQR; not in a single Annex-II-structured doc |
| Information supplied with device (labelling) | IVD label, Instructions for Use | GAP — no formal IFU exists |
| Design and manufacturing information | Architecture, SOUP list, build scripts | DONE — `docs/ARCHITECTURE.md`, `docs/SOUP_LIST.md` |
| GSPR checklist (cross-reference table) | Each GSPR mapped to evidence | PARTIAL — RTM covers IEC 62304 / IVDR / ISO 15189 clauses |
| Benefit-risk analysis | Summary of risks vs clinical benefit | PARTIAL — in RMF §5.6 |
| Product verification and validation | Test results | DONE — SQR §4.3 |
| Clinical evidence | Performance data and publications | PARTIAL — paper submitted |
| Post-market surveillance plan | Monitoring plan, serious incident reporting | GAP |
| UDI (Unique Device Identifier) | Assigned by manufacturer before CE marking | GAP |
| EU Declaration of Conformity | Signed statement of GSPR compliance | GAP |

**Implementation steps to complete Annex II:**
1. Write a standalone Instructions for Use (IFU) document covering: intended use, contraindications, required hardware, installation, validation before clinical use, and contact for problem reporting.
2. Produce a GSPR checklist document cross-referencing each Annex I §17 requirement to evidence.
3. Assign a UDI-DI via GS1 or HIBCC once a legal manufacturer entity is identified.
4. Draft and sign a Declaration of Conformity (DoC) after all GSPRs are satisfied.
5. Write a Post-Market Surveillance (PMS) plan: define serious incident threshold, reporting route to national competent authority, periodic safety update schedule.

---

## 4. IEC 62304:2006+AMD1:2015 — Software Lifecycle

This standard defines processes for developing, maintaining, and retiring medical device software. fastp-gpu is treated as **Class B** (no `HARDWARE_DEVICE` component; failures can contribute to but not directly cause serious injury without clinical review).

### 4.1 Clause-by-clause implementation checklist

| Clause | Requirement | Implementation step | Status |
|---|---|---|---|
| 4.1 | Quality management system | See §3.3 above | PARTIAL |
| 4.2 | Risk management | ISO 14971 RMF maintained; risk controls are source-code-level | DONE |
| 5.1 | Software development plan | `scripts/build_all.sh`, `scripts/run_tests.sh`, `scripts/run_benchmark.sh` define the process; canonical scripts rule enforced by `copilot-instructions.md` | DONE |
| 5.2 | Software requirements analysis | FR-01 to FR-07, NFR-01 to NFR-04 in SQR §3; traceability in RTM | DONE |
| 5.3 | Software architectural design | `docs/ARCHITECTURE.md`; thread-budget invariants in `src/writerthread.cpp` | DONE |
| 5.4 | Software detailed design | Inline code comments; GPU pipeline design in `docs/CUDA_ACCELERATION.md` | PARTIAL — no separate detailed design document |
| 5.5 | Software unit implementation | Source code with unit tests (`fastp test`); CI via `scripts/run_tests.sh` | DONE |
| 5.5.2 | Error handling (Class B) | All error paths call `error_exit()` (exit 255); H-03, H-11 fixed; quality byte range checked | DONE |
| 5.6 | Software integration testing | Tier 2 CPU↔GPU regression; `scripts/run_benchmark.sh` preflight | DONE |
| 5.7 | Software system testing | 12-test suite across 3 tiers; all pass | DONE |
| 5.8 | Software release | `scripts/local/publish_public.sh` + `scripts/local/release_public.sh`; SHA-256 in `release-artifact/checksums.sha256`; Zenodo DOI | DONE |
| 6.1 | Software maintenance plan | Maintenance via work repo rebases; `docs/UPSTREAM_REJECTED.md` tracks rejected upstream commits | PARTIAL — no formal maintenance SOP |
| 7.1 | Software risk management process | Integrated into ISO 14971 RMF | DONE |
| 7.2 | Identify software items that could contribute to a hazardous situation | RMF hazard table H-01 to H-11; all mapped to source locations | DONE |
| 7.3 | Evaluate published anomalies | SQR §6 anomaly register; resolved anomalies documented with fix date and test | DONE |
| 8.1 | Configuration management plan | Git version control; `scripts/version_manager.sh`; `FASTP_VER` in `src/common.h` | DONE |
| 8.1.2 | SOUP identification | `docs/SOUP_LIST.md` with name, version, licence, CVE status | DONE |
| 8.2 | Change control | Changes only via commits to work repo; canonical scripts must pass before release | DONE |
| 9 | Problem resolution | New anomalies added to SQR §6; each triggers a new test; CAPA trail in Git history | DONE |

**Remaining gaps:**
- §5.4: Write a Software Detailed Design Document covering each module's interface contract, data flow, and concurrency model.
- §6.1: Write a Software Maintenance Plan covering: rebase frequency, SOUP update trigger, CVE monitoring procedure.

### 4.2 Software Detailed Design Document (DDD) — outline (GAP: requires formal document)

IEC 62304 §5.4 requires a detailed design that specifies, for each software unit, its interface contract, inputs/outputs, and how it handles errors. The outline below is the minimum required content for a Class B DDD for fastp-gpu. Each section must be completed and stored as `docs/SOFTWARE_DETAILED_DESIGN.md` (or equivalent) before Notified Body review.

| Module | File(s) | Interface inputs | Interface outputs | Error handling |
|---|---|---|---|---|
| FASTQ reader | `src/fastqreader.cpp`, `src/fastqreader.h` | File path, buffer size, encoding hint | `Read*` struct (name, sequence, quality, strand, length) | `error_exit()` on: truncated record, invalid strand separator, quality length mismatch, quality byte out of range [33–126] |
| Adapter trimmer | `src/adaptertrimmer.cpp` | `Read*`, `Options*` | `Read*` (trimmed), `FilterResult` contribution | Returns unmodified read on no match; no error path modifies the exit code |
| Quality filter | `src/filter.cpp` | `Read*`, `Options*` | Pass/fail decision + `FilterResult` bucket | No external error paths; invalid read rejected at reader stage |
| PE processor | `src/peprocessor.cpp` | Paired read packs from reader queue | Output packs to writer queue, `FilterResult[]`, pre/post stats | `error_exit()` on PE count mismatch; read conservation assertion after merge |
| SE processor | `src/seprocessor.cpp` | Single read packs | Output packs, `FilterResult[]`, pre/post stats | Read conservation assertion after merge |
| Writer thread | `src/writerthread.cpp` | Output packs, compression threads = `-w` (PE: `-w/2` per stream) | Compressed `.fastq.gz` R1/R2 | `error_exit()` on write failure; thread count derived from `Options->thread` |
| GPU compressor | `src/cuda_gzip.cu`, `src/bgzf_writer.cpp` | Raw FASTQ data chunk | Compressed chunk | `error_exit()` on CUDA error; no CPU fallback for partial chunk |
| JSON reporter | `src/jsonreporter.cpp` | `FilterResult`, pre/post stats | JSON file | `error_exit()` on file open failure |
| HTML reporter | `src/htmlreporter.cpp` | Stats objects | HTML file | `error_exit()` on file open failure |

**Concurrency model (mandatory for IEC 62304 §5.3.5 thread safety):**
- Reader threads (count: 1 per stream): pull from `FastqReader`, push to `SingleProducerSingleConsumerList<nthreads>` read queue.
- Worker threads (count: `-w`): pop read pairs from queue, run adapter trimming and quality filtering, push output packs to writer queue.
- Writer thread (count: 1 per output stream): pop from writer queue, compress with libdeflate or igzip (thread pool size = `-w/2` per PE stream), write to disk.
- GPU path: worker thread hands raw reads to CUDA kernel for compression after filtering; CUDA kernel is synchronous per chunk.
- **Invariant:** No shared mutable state between worker threads except the lock-free queues; all per-thread `FilterResult` accumulators are merged after all workers complete.

### 4.3 Software Maintenance Plan — outline (GAP: requires formal document)

IEC 62304 §6.1 requires a maintenance plan before a device is released. Store the completed plan as `docs/SOFTWARE_MAINTENANCE_PLAN.md`. Minimum required content:

**1. Scope:** This plan covers all updates to fastp-gpu after the initial release (v1.3.3-d0bromir), including upstream rebases, SOUP updates, bug fixes, and performance improvements.

**2. Maintenance triggers and response times:**

| Trigger | Assessment deadline | Resolution deadline |
|---|---|---|
| Critical safety bug (silent incorrect output, exit 0 on error) | 24 hours | 7 days; emergency release if patient impact possible |
| Non-critical bug (performance, cosmetic) | 7 days | Next scheduled release |
| New upstream OpenGene/fastp release | 30 days | Evaluate and rebase or document rejection per `docs/UPSTREAM_REJECTED.md` |
| SOUP CVE published affecting a component | 48 hours | 14 days; assess exploitability in this use case |
| IVDR / IEC 62304 regulatory change | 90 days | Update documentation and re-assess classification if needed |

**3. SOUP CVE monitoring procedure:**
1. Subscribe to security advisories for: libdeflate, ISA-L, zlib, CUDA, nvCOMP, OpenSSL.
2. Review NIST NVD quarterly (https://nvd.nist.gov/) for all SOUP components listed in `docs/SOUP_LIST.md`.
3. On new CVE: assess exploitability in the fastp-gpu data flow (note: all compressed input is quality-range-validated before reaching SOUP libraries; attack surface is limited).
4. Update `docs/SOUP_LIST.md` with CVE ID, assessment, and resolution.
5. If the SOUP update changes API or behaviour, re-run the full test suite and update the SOUP version in `docs/SOUP_LIST.md` and the version string in `docs/RISK_MANAGEMENT.md §5.4`.

**4. Rebase procedure:** See `/memories/repo/rebase-playbook.md` and `docs/UPSTREAM_REJECTED.md`. After every rebase: run `scripts/build_all.sh all`, run `scripts/run_tests.sh`, confirm Tier 2 JSON equivalence.

**5. Version management:** `scripts/version_manager.sh set <ver>` updates `src/common.h:FASTP_VER`; release tags follow the scheme `v<UPSTREAM>-fastp-d0bromir.<N>` (see `docs/VERSION_MANAGEMENT.md`).

---

## 5. ISO 14971:2019 — Risk Management

| Clause | Requirement | Implementation step | Status |
|---|---|---|---|
| 4.1 | Risk management plan | RMF §1–§3 | DONE |
| 4.2 | Risk management file | `docs/RISK_MANAGEMENT.md` | DONE |
| 5.2 | Intended use and reasonably foreseeable misuse | RMF §2 | DONE |
| 5.4 | Hazard identification | RMF §3 (11 hazards) | DONE |
| 5.5 | Risk estimation | Severity × Probability matrix, RMF §4 | DONE |
| 5.6 | Risk evaluation | Threshold ≤ 3; all hazards at or below threshold | DONE |
| 6.2 | Risk control option analysis | Code-level fixes preferred over policy; all hazards now have code fixes | DONE |
| 6.3 | Implementation and verification | Source code changes + test suite; all fixes verified by automated tests | DONE |
| 6.5 | Benefit-risk analysis | RMF §5.6; 3× throughput benefit stated | PARTIAL — benefit stated qualitatively; quantitative clinical benefit not independently validated |
| 7.1 | Evaluation of overall residual risk | All residual risks ≤ 3; documented in RMF §5.6 | DONE |
| 7.4 | Risk management report | RMF §5.5 hazard fix summary table | DONE |
| 9 | Post-production information | No formal PMS plan exists | GAP |

**Remaining gap:** ISO 14971 §9 requires collecting post-production information (incident reports, near-misses, new hazard evidence). Implement a lightweight process: create a GitHub Issues template for incident reports; assign one person to review quarterly and update the RMF if new hazards are identified.

### 5.2 Post-Market Surveillance plan — outline (GAP: requires formal document)

ISO 14971 §9 and IVDR Annex III require a written PMS plan before market release. Store the completed plan as `docs/POST_MARKET_SURVEILLANCE_PLAN.md`. Minimum required content:

**1. Scope:** Surveillance of fastp-gpu v1.3.3-d0bromir and all subsequent releases in clinical use.

**2. Information sources to monitor:**

| Source | Frequency | Responsible person |
|---|---|---|
| GitHub Issues (public repo `d0bromir/fastp-gpu`) | Weekly | Software lead |
| Upstream OpenGene/fastp issue tracker | Monthly | Software lead |
| SOUP CVE feeds (NVD, vendor advisories) | Quarterly | Software lead |
| Publications citing fastp-gpu | Quarterly | Software lead |
| User-reported incidents from deploying labs | As received | Software lead → escalate within 48 h if patient safety implicated |
| EUDAMED SCENIHR / MDCG notices | Quarterly | Regulatory lead |

**3. Incident classification and reporting deadlines:**

| Incident type | IVDR Art 87 category | Reporting deadline |
|---|---|---|
| Silent output corruption causing incorrect variant call used in patient treatment | Serious incident | 15 days (2 days if life-threatening) |
| Tool crashes with non-zero exit code; batch halted; patient result delayed | Incident | 15 days |
| Performance regression identified; no patient impact | Non-reportable | Document internally |
| New CVE in SOUP assessed as non-exploitable in this use case | Non-reportable | Update SOUP list |

**4. Periodic safety update schedule:**
- **Annual PSUR:** Review all incidents, anomalies, SOUP CVEs, and new hazard evidence. Update RMF if new hazards are identified. Produce a Periodic Safety Update Report per IVDR Annex III §2.
- **Trigger-based review:** Any serious incident triggers an immediate RMF review and, if a new hazard is identified, an emergency release with the fix.

**5. Feedback loop into risk management:**
New hazard evidence → new row in `docs/RISK_MANAGEMENT.md §4` → code fix → new test in `scripts/run_tests.sh` → new release → updated SOUP list and PMS record.

**6. Competent authority contact:** Report serious incidents to the national competent authority of the EU member state where the deploying lab is located (e.g. BfArM for Germany, ANSM for France, MHRA for UK post-Brexit). Use the EUDAMED serious incident reporting module once registered.

---

## 6. ISO 15189:2022 — Medical Laboratory Requirements

This standard applies to the **end-user laboratory**, not the software manufacturer. Laboratories using fastp-gpu must satisfy:

| Clause | Requirement for the lab | What the lab must do |
|---|---|---|
| §6.6.1 | Equipment suitable for intended use | Validate fastp-gpu on their specific hardware before clinical use; run `scripts/run_tests.sh` on their cluster |
| §6.6.2 | Equipment performance verified before use | Retain `run_tests.sh` output as installation qualification (IQ) evidence |
| §6.6.3 | Equipment maintained and recalibrated | Re-run `run_tests.sh` after any software update or GPU hardware change |
| §7.3.1 | Examination procedures validated | Run the benchmark on lab-representative data; record JSON output vs reference |
| §7.3.2 | Verification of examination procedures | Periodic re-run of full test suite; compare md5 of outputs on stable reference FASTQ |
| §7.8 | Reporting of results | fastp-gpu JSON quality report must be archived alongside variant call results for traceability |
| §8.6 | Nonconforming work | If `run_tests.sh` fails, the batch must not proceed to clinical reporting; establish a stop-process SOP |
| §8.7 | Data and information management | `checksums.sha256` of the deployed binary must be recorded in the lab's QMS |

**Implementation steps for labs:**
1. Before first clinical use: run `bash scripts/run_tests.sh` on the lab system; archive the output.
2. Record the SHA-256 of `./fastp` and `./fastp-cpu` in the instrument/software register.
3. After any fastp-gpu update: repeat step 1–2; require a clinical scientist sign-off.
4. After any GPU hardware change: repeat step 1–2.
5. Archive the fastp JSON report for every clinical run alongside the final variant call file.

---

## 7. Step-by-Step Roadmap to Full EU Clinical Deployment

The following ordered steps take the project from its current state to a position where a regulated EU laboratory can deploy it under IVDR.

### Phase 1 — Engineering complete (DONE as of 2026-05-10)
- [x] All 11 hazards mitigated with code-level fixes
- [x] 12-test automated suite; all pass
- [x] SQR, RMF, SOUP list, RTM produced
- [x] Zenodo DOI archived; SHA-256 published
- [x] Peer-reviewed paper submitted (BioInfoMed 2026)

### Phase 2 — Regulatory documentation (weeks 1–4)
- [ ] Write Instructions for Use (IFU) document
- [ ] Write GSPR cross-reference checklist (Annex I vs evidence)
- [ ] Write Software Detailed Design Document (IEC 62304 §5.4)
- [ ] Write Software Maintenance Plan (IEC 62304 §6.1)
- [ ] Write Post-Market Surveillance plan (IVDR Annex III; ISO 14971 §9)
- [ ] Produce formal Annex II Technical Documentation package

### Phase 3 — Legal and organisational (weeks 4–8)
- [ ] Identify legal manufacturer (institution, spin-out, or partner)
- [ ] Assign EU Authorised Representative if manufacturer is non-EU
- [ ] Obtain UDI-DI from GS1 or HIBCC
- [ ] Register in EUDAMED (manufacturer + device registration)
- [ ] Establish or extend existing EN ISO 13485 QMS to cover this product
- [ ] Draft and sign Declaration of Conformity

### Phase 4 — Clinical validation (weeks 4–12, parallel)
- [ ] Run prospective performance study on clinical FASTQ samples with known variant ground truth
- [ ] Produce clinical evidence summary per MDCG 2020-1
- [ ] Address any Notified Body queries

### Phase 5 — Deployment and surveillance (ongoing)
- [ ] Laboratories run `scripts/run_tests.sh` as installation qualification
- [ ] Periodic SOUP CVE monitoring (quarterly)
- [ ] Incident reports reviewed quarterly; RMF updated if new hazards identified
- [ ] Post-market periodic safety update (PSUR) produced annually

---

*End of document.*
