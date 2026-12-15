# UAE GRC Multi-Framework Crosswalk & Gap Analyzer (ISO 27001 ↔ UAE IA & PDPL)

An AI-assisted Governance, Risk, and Compliance (GRC) gap analyzer that maps an organization's **ISO/IEC 27001:2022 Statement of Applicability (SoA)** against the **UAE Information Assurance (IA) Regulation** and **UAE Federal Decree-Law No. 45 of 2021 (PDPL)**.

## Key Capabilities
- **Deterministic Crosswalk Backbone:** Joins uploaded ISO 27001 controls against a curated `ISO 27001 ↔ UAE IA ↔ UAE PDPL` mapping table so control IDs and article citations are grounded rather than hallucinated.
- **Blind-Spot Detection:** Flags ISO 27001 controls marked *Not Applicable* that violate mandatory UAE IA or PDPL provisions, and injects net-new statutory obligations (such as RoPA under Art. 7 and DPIAs under Art. 21).
- **100% Local & Air-Gapped AI:** Runs offline via **Ollama** with **Pydantic** structured JSON outputs ensuring sensitive audit artifacts never leave local infrastructure.
- **Audit-Ready Remediation Workbook:** Exports a color-coded Excel remediation tracker with risk ratings, missing local requirements, actionable steps, target artifacts, and legal/DPO sign-off flags.
