"""trace_check.py - a small design-control traceability checker for AI software as a medical device (AI-SaMD).
Reads a trace matrix (requirements, hazards/risk controls, verification tests, results) and reports gaps that a
reviewer would otherwise find by hand: requirements with no test, hazards with no risk control, risk controls that are
never verified, failing or missing results, orphan tests, and model-version drift between test evidence and release.
The example matrix (example_trace_matrix.csv) is ILLUSTRATIVE ONLY: an invented AI prostate-biopsy triage assistant,
not any real product or company document."""
import pandas as pd, sys
m = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "example_trace_matrix.csv").fillna("")
reqs = m[m.type == "requirement"]; haz = m[m.type == "hazard"]; ctl = m[m.type == "risk_control"]; tst = m[m.type == "test"]
release_model = sys.argv[2] if len(sys.argv) > 2 else "model-v2.1"
issues = []
def links(row): return [x.strip() for x in row.links.split(";") if x.strip()]
tested = {l for _, t in tst.iterrows() for l in links(t)}
for _, r in reqs.iterrows():
    if r.id not in tested: issues.append(("HIGH", r.id, "requirement has no verification test", r.text))
for _, h in haz.iterrows():
    if not any(h.id in links(c) for _, c in ctl.iterrows()): issues.append(("HIGH", h.id, "hazard has no risk control", h.text))
for _, c in ctl.iterrows():
    if c.id not in tested: issues.append(("HIGH", c.id, "risk control is never verified", c.text))
known = set(m.id)
for _, t in tst.iterrows():
    if not links(t): issues.append(("MEDIUM", t.id, "orphan test (traces to nothing)", t.text))
    for l in links(t):
        if l not in known: issues.append(("MEDIUM", t.id, f"links to unknown id {l}", t.text))
    if t.result.lower() not in ("pass",): issues.append(("HIGH" if t.result.lower() == "fail" else "MEDIUM", t.id, f"result is '{t.result or 'missing'}'", t.text))
    if t.model_version and t.model_version != release_model: issues.append(("HIGH", t.id, f"evidence is for {t.model_version}, release is {release_model}", t.text))
rep = pd.DataFrame(issues, columns=["severity", "id", "issue", "text"]).sort_values(["severity", "id"])
print(f"{len(reqs)} requirements, {len(haz)} hazards, {len(ctl)} risk controls, {len(tst)} tests -> {len(rep)} issues "
      f"({(rep.severity == 'HIGH').sum()} high)\n")
print(rep.to_string(index=False))
rep.to_csv("trace_gaps_report.csv", index=False)
