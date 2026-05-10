# EU IVD Software Standards — Reference Overview

**Document ID:** REF-IVDSW-001  
**Document version:** 1.0  
**Date:** 2026-05-10  
**Scope:** EU regulatory and harmonised standards applicable to in-vitro diagnostic (IVD) software used in clinical sequencing pipelines  
**Intended audience:** Software developers, quality managers, regulatory affairs specialists deploying IVD FASTQ preprocessing or bioinformatics tools under EU IVDR

---

## 1. Standard hierarchy and interrelationships

The EU regulatory framework for IVD software is layered. The regulation (IVDR) sits at the top and mandates compliance with harmonised standards; conformance to those standards creates a presumption of compliance with the corresponding IVDR requirements.

```
EU IVDR 2017/746  (legal obligation — Regulation)
 ├── Annex I §17  → IEC 62304   (software lifecycle)
 ├── Article 10(2) → ISO 14971  (risk management)
 ├── Article 10(6) → EN ISO 13485  (QMS)
 ├── Annex XIII   → MDCG 2020-1  (clinical evidence)
 └── Annex II     → MDCG 2022-2  (validation documentation)

ISO 15189  (end-user laboratory obligation — separate from manufacturer)

MDCG guidance documents  (non-binding interpretation; adopted by Notified Bodies)
```

**Transitional provisions (IVDR Article 110):** Class B IVD software placed on the market before 2022-05-26 has transitional relief until **2026-05-26**, after which full IVDR compliance applies. Software updated after that date resets the transitional clock and requires immediate compliance.

---

## 2. Applicable standards — full detail

### EU IVDR 2017/746

- **Role:** Primary legal obligation. Mandatory for any IVD software placed on the EU market after May 2026. Non-compliance means the device cannot be CE marked.
- **Official source:** https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32017R0746
- **Key articles:**
  - **Art 2(2):** Defines "in vitro diagnostic medical device" — software that analyses in-vitro data to make a medical decision qualifies.
  - **Art 10:** General manufacturer obligations — QMS, risk management, technical documentation, EUDAMED registration, serious incident reporting, post-market surveillance.
  - **Art 17:** Declaration of Conformity — the manufacturer must draw up a DoC before placing the device on the market.
  - **Art 24:** UDI — every device must have a Unique Device Identifier; basic UDI-DI must be registered in EUDAMED before market release.
  - **Art 87:** Serious incident reporting — any malfunction that could cause patient harm must be reported to the national competent authority within 15 days (or 2 days if immediate danger to life).
  - **Annex I:** General Safety and Performance Requirements (GSPRs) — §17 covers software-specific requirements; §1 covers general patient safety.
  - **Annex II:** Technical documentation requirements — the complete dossier a Notified Body or competent authority will review.
  - **Annex III:** Post-market surveillance plan requirements and periodic reporting (PSUR, PMCFR where applicable).
  - **Annex VIII, Rule 7:** Classification rule for IVD software. Software not covered by Rules 1–6 defaults to Class A. If a defect can cause indirect patient harm through erroneous results, Notified Bodies typically expect Class B or above; the manufacturer must document the classification rationale.
  - **Annex XIII:** Clinical performance evaluation — scientific validity, analytical performance, and clinical performance must all be addressed.

### IEC 62304:2006+AMD1:2015

- **Role:** Harmonised standard for medical device software lifecycle processes. Compliance creates a presumption of conformance with IVDR Annex I §17.1–17.4.
- **Official source:** https://www.iso.org/standard/38421.html
- **Safety classes:**
  - **Class A:** No injury or damage to health possible.
  - **Class B:** Non-serious injury possible.
  - **Class C:** Death or serious injury possible.
  - Most bioinformatics preprocessing tools that feed diagnostic decisions fall Class B.
- **Key clauses:**
  - **§4:** Quality management integration, risk management process integration.
  - **§5:** Software development — planning (5.1), requirements (5.2), architectural design (5.3), detailed design (5.4), unit implementation (5.5), integration testing (5.6), system testing (5.7), release (5.8).
  - **§5.5.2 (Class B requirement):** Software items shall be designed to detect and handle errors from external software (SOUP) or from the environment. For input-processing tools this means: malformed input records, invalid data values, and structural mismatches must terminate with a non-zero exit code and must not produce incorrect output silently. Silent pass-through of malformed data is a Class B non-conformance.
  - **§6:** Software maintenance — maintenance plan (6.1), problem and modification analysis (6.2.4), implementation, verification.
  - **§7:** Software risk management — identifying which software items could contribute to a hazardous situation (7.2), evaluating published anomalies in SOUP (7.3).
  - **§8:** Configuration management — SOUP identification (8.1.2), change control (8.2), version control.
  - **§9:** Problem resolution process — problem reports, investigation, resolution with documented root cause.
- **AMD1:2015 additions:** Tightens SOUP handling obligations. SOUP items must be listed with version, licence, and a published-anomaly assessment. For each SOUP item, the manufacturer must assess whether known anomalies can affect the device's intended use. This assessment must be documented and revisited when new CVEs are published.

### ISO 14971:2019

- **Role:** International standard for risk management for medical devices. IVDR Article 10(2) requires manufacturers to maintain a risk management system; ISO 14971 is the recognised implementation method.
- **Official source:** https://www.iso.org/standard/72704.html
- **Key clauses:**
  - **§4.1:** Risk management plan — defines scope, activities, risk acceptability criteria, and responsibilities. Must be established before development begins.
  - **§4.2:** Risk management file — the collection of all records produced by the risk management activities.
  - **§5.2:** Intended use and reasonably foreseeable misuse — both must be documented and hazard analysis must cover misuse scenarios.
  - **§5.4:** Hazard identification — systematic identification of hazards associated with the device and its use environment.
  - **§5.5:** Risk estimation — each hazard assessed for severity and probability.
  - **§5.6:** Risk evaluation — compare estimated risk against acceptability criteria.
  - **§6.2:** Risk control option analysis — prefer eliminating the hazard or reducing it in the design over procedural or information-based controls.
  - **§6.3:** Implementation and verification of risk controls — every control measure must be implemented and its effectiveness verified (test evidence required).
  - **§6.5:** Benefit-risk analysis — if residual risk remains, demonstrate that the benefit of the device outweighs the residual risk.
  - **§7.1:** Overall residual risk evaluation — after all controls, confirm that aggregate residual risk is acceptable.
  - **§8:** Risk management review — formal review of the complete risk management file before release.
  - **§9:** Post-production information — a process for collecting field data (incidents, near-misses, published literature on new hazards) and feeding it back into the risk management process. This is the basis for the post-market surveillance plan.
- **Key change from 2007 edition:** ISO 14971:2019 requires probability to be stated quantitatively where data are available, or qualitatively with documented justification. It also strengthens the benefit-risk analysis requirement and emphasises evaluating residual risk against the current state-of-the-art.

### ISO 15189:2022

- **Role:** Sets quality and competence requirements for medical laboratories. This is an **end-user laboratory obligation** — the laboratory deploying the software must comply; the software manufacturer's obligation is to provide means for the lab to fulfil §6.6 and §7.3.
- **Official source:** https://www.iso.org/standard/76677.html
- **Key clauses affecting software tools:**
  - **§6.6.1:** Equipment (including software) must be suitable for the intended use and validated before clinical deployment.
  - **§6.6.2:** Performance must be verified before use — the lab must run the supplier's validation suite and retain the output as installation qualification (IQ) evidence.
  - **§6.6.3:** Equipment must be maintained and performance re-verified after changes.
  - **§7.3.1:** Examination procedures must be validated before routine clinical use.
  - **§7.3.2:** Verification procedures must be documented and periodically repeated.
  - **§7.8:** The complete audit trail — software version, configuration, inputs, and the tool's quality report — must accompany the reported clinical result.
  - **§8.6:** If the tool produces an error or fails validation, the batch must not proceed to clinical reporting without documented review.
  - **§8.7:** Data and information management — the SHA-256 or equivalent checksum of the deployed binary must be recorded in the laboratory's QMS.
- **Manufacturer's obligation:** Supply a validation procedure (test script or protocol) that the laboratory can run on their own hardware. Document minimum hardware requirements and the expected test output. Provide a mechanism for the laboratory to confirm binary integrity (e.g. published checksums).

### EN ISO 13485:2016+A11:2021

- **Role:** Medical device quality management system (QMS) standard. Notified Bodies expect EN ISO 13485 certification or an equivalent QMS for any manufacturer seeking CE marking under IVDR.
- **Official source:** https://www.iso.org/standard/59752.html
- **Key clauses for a software-only manufacturer:**
  - **§4.1:** General QMS requirements — documented processes, identified process interactions, assigned resources.
  - **§4.2:** Documentation requirements — Quality Manual, procedures, work instructions, records.
  - **§6.3:** Infrastructure — the software development environment (compiler, build system, test framework) is part of the infrastructure and must be controlled and validated.
  - **§7.3:** Design and development — planning (7.3.2), inputs (7.3.3), outputs (7.3.4), design review (7.3.5), verification (7.3.6), validation (7.3.7), change control (7.3.9). Each corresponds to a stage in the IEC 62304 lifecycle.
  - **§8.2.4:** Monitoring and measurement — test results constitute objective evidence of product conformance.
  - **§8.3:** Control of nonconforming product — a documented anomaly register with root cause, corrective action, and re-test evidence.
  - **§8.5:** Improvement — a CAPA (Corrective and Preventive Action) process driven by anomaly register entries and risk management updates.
- **A11:2021 amendment:** Aligns EN ISO 13485 with IVDR. Requires that applicable regulatory requirements are identified as part of the QMS and tracked through the product lifecycle.

### MDCG 2019-11 — Software qualification and classification

- **Role:** Authoritative guidance on when software qualifies as an IVD medical device under IVDR and which class applies under Annex VIII.
- **Official source:** https://health.ec.europa.eu/system/files/2021-03/md_mdcg_2019_11_guidance_en.pdf
- **Qualification algorithm (Appendix I):**
  1. Does the software perform an action on data beyond mere storage, archival, lossless compression, search, or display? If **yes**, continue. If no, the software does not qualify as an IVD MD.
  2. Is that action intended to benefit individual patients? If **yes**, the software qualifies as an IVD medical device. If no, it is a general-purpose tool and does not require IVDR compliance.
  - FASTQ preprocessing tools that feed variant calling or diagnostic pipelines typically answer **yes** to both questions and therefore qualify as IVD medical devices.
- **Classification under Annex VIII Rule 7:**
  - Class A: lowest risk; no significant clinical decision impact.
  - Class B: non-serious indirect harm possible through erroneous results; no Notified Body required but documentation expected.
  - Class C/D: serious harm possible; Notified Body mandatory.
  - For FASTQ QC tools, a conservative Class B treatment is appropriate when pipeline errors could affect diagnosis or treatment planning, even if the tool does not produce a final clinical result itself.
- **Key principle:** The **intended purpose** declared by the manufacturer is the deciding factor, not the underlying technology. Document the intended purpose explicitly and review it with every release.

### MDCG 2020-1 — Clinical evidence for IVD software

- **Role:** Guidance on what constitutes sufficient clinical performance evidence for IVD software under IVDR Annex XIII.
- **Official source:** https://health.ec.europa.eu/system/files/2020-09/md_mdcg_2020-1_guidance_ivd_clinicalevidence_en.pdf
- **Three-part evidence framework:**
  - **Scientific validity:** Demonstrate that the biological and computational principles underlying the software are supported by peer-reviewed literature. Cite the original publications for the algorithms implemented.
  - **Analytical performance:** Demonstrate that the software correctly performs its stated function. Evidence includes: output equivalence vs an established reference tool, determinism testing (identical output on repeated runs), and cross-environment consistency.
  - **Clinical performance:** Demonstrate that using the software does not change clinical outcomes relative to established methods. This requires a prospective study on samples with known ground truth or a retrospective comparison of clinical results obtained with and without the tool.
- **Equivalence route (Annex XIII §1.5):** If the software is claimed equivalent to a predicate tool with established clinical adoption, document the equivalence in sufficient technical and biological detail. A byte-identical output comparison on a reference dataset is strong analytical evidence; it does not substitute for clinical performance data.

### MDCG 2022-2 — General principles of software validation

- **Role:** Guidance on how to validate medical device software and what the validation documentation must contain.
- **Official source:** https://health.ec.europa.eu/system/files/2022-05/mdcg_2022-2_en.pdf
- **Required documentation elements:**
  - **Validation plan:** Describes the scope, test approach, acceptance criteria, and why the chosen tests are sufficient to demonstrate fitness for intended use.
  - **Test protocol:** Step-by-step test procedures, reproducible by an independent party.
  - **Test results:** Executed protocol with actual outputs, pass/fail status, and the tester identity and date.
  - **Traceability:** Every test traces to a requirement and to a risk control. Gaps in traceability are non-conformances.
  - **Regression testing:** Any change to the software requires re-running the full test suite before release.
  - **SOUP validation:** For each SOUP item, document how it was verified for fitness for purpose in this specific use — version used, test that exercises its output, and CVE assessment.
- **Validation vs verification:** Verification confirms the software was built correctly (tests pass). Validation confirms the correct software was built (outputs are appropriate for the intended clinical use). Both are required.

### MDCG 2021-6 — Significant changes to legacy devices

- **Role:** Guidance on what constitutes a "significant change" that resets a device's regulatory clock under IVDR transitional provisions.
- **Official source:** https://health.ec.europa.eu/system/files/2021-07/mdcg_2021-6_en.pdf
- **What counts as a significant change:**
  - Changes to the intended purpose.
  - Changes to performance characteristics that could affect safety or clinical results.
  - Changes to the technological principle of operation.
  - Changes that affect the benefit-risk profile.
- **What does not count:**
  - Bug fixes that improve safety without changing intended purpose.
  - Performance improvements (e.g. GPU acceleration) that do not alter the clinical output.
  - Documentation updates.
- **Practical obligation:** Every release must include a documented assessment of whether changes since the previous release are "significant" under MDCG 2021-6. Store this assessment in the release notes or in the risk management file change log.

### MDCG 2021-24 — UDI guidance for IVD software

- **Role:** Guidance on UDI assignment, registration, and labelling for IVD software under IVDR Art 24.
- **Official source:** https://health.ec.europa.eu/system/files/2021-12/mdcg_2021-24_en.pdf
- **Key requirements for software distributed as a file:**
  - The **UDI-DI** (device identifier, assigned by the issuing entity GS1 or HIBCC) identifies the software product and must be registered in EUDAMED before market release.
  - The **UDI-PI** (production identifier) includes the software version and must change with each new version.
  - For software-only devices, the UDI appears in the download location, the accompanying documentation, and any electronic labelling. Physical labelling on packaging is required only if physical media is distributed.
  - The UDI-DI must be declared in the EU Declaration of Conformity.
- **Practical steps:** Obtain a GS1 Company Prefix or HIBCC Labeller Identification Code; assign a UDI-DI for each distinct software product; assign a UDI-PI for each software version; register in EUDAMED; include UDI in release notes and download page.

---

## 3. Standards not applicable

| Standard | Reason not applicable |
|---|---|
| EU MDR 2017/745 | MDR applies to non-IVD medical devices; IVD software is governed by IVDR |
| EU AI Act 2024/1689 | The AI Act applies to "AI systems" using machine learning or statistical inference per Art 3(1); rule-based algorithms (pattern matching, threshold filtering, deterministic quality scoring) do not qualify |
| FDA 21 CFR Part 820 / Part 11 | US regulation; not applicable for EU-only deployment |
| HIPAA | US privacy law; EU equivalent is GDPR, which applies to the laboratory information system processing patient identifiers, not to tools that process de-identified sequence data |
| IEC 60601 | Electrical safety standard for hardware medical devices with a direct patient connection; not applicable to software-only tools |
| ISO/IEC 25010 | Software quality model; useful for internal quality assessment but not required by IVDR or IEC 62304 |

---

*End of document.*
