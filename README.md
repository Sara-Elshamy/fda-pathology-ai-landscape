> Independent analysis on public data by Sara Elshamy. Not affiliated with or endorsed by Roche or the FDA.

# Digital pathology AI in FDA's list, plus a trace-matrix gap checker for AI-SaMD

Independent work on public data. Not affiliated with Roche or the FDA.

## Part 1: the regulatory landscape (FDA AI-Enabled Medical Devices list, 1,614 devices through 06/29/2026)
- Pathology is tiny: **10 devices (0.6%)**, against 76% for radiology.
- Pathology AI usually needs a **new pathway**: 60% came through De Novo or PMA, versus **3.8% of all AI devices**. In practice, the first company in a pathology niche pays to create the regulation.
- Followers then use 510(k):
  - Paige Prostate's De Novo (2021) created 21 CFR 864.3750 (code QPN). Ibex's Galen Second Read followed by 510(k) in Jan 2025, **3.3 years later**.
  - ArteraAI Prostate's De Novo (Jul 2025) created 864.3755. ArteraAI Breast reached the market by 510(k) **9 months later**.
- AI clearances overall grew from 27 (2017) to 335 (2025). Pathology had 4 in 2025, its biggest year so far.
- **Data-quality note:** the AutoPap 300 entry (1995 PMA) carries product code NMN, which openFDA lists as "Instrument, Clip, Forming/Cutting, Reprocessed". That's very likely a coding error in the list. Anyone counting devices by product code should check codes like this.
- **Limitation:** the panel field is the *lead* panel only. Pathology-adjacent AI filed under Hematology or other panels is not counted here.

## Part 2: `trace_check.py`, a design-control traceability gap checker
The Roche posting mentions integrating the trace matrix with design-control compliance for AI-SaMD. I wrote a small checker that reads a requirements / hazards / risk controls / tests matrix and flags:
- requirements with no verification test;
- hazards with no risk control;
- risk controls never verified;
- failing or missing results;
- orphan tests;
- **model-version drift**: test evidence recorded against an older model than the one being released. This failure is specific to AI-SaMD, because the model changes more often than the rest of the software.

On the illustrative matrix (`example_trace_matrix.csv`, an invented prostate-biopsy triage assistant), it finds 6 issues, 5 of them high severity. For example:
- a site-shift hazard with no control;
- a failing blurred-slide test;
- audit-log evidence from model-v2.0 for a v2.1 release.

This is the kind of check an agent could run on every commit. It's deterministic, so its output can be audited, which matters more in regulated software than cleverness.

Files: `pathology_landscape.py`, `pathology_ai_devices.csv`, `trace_check.py`, `example_trace_matrix.csv`, `trace_gaps_report.csv`.

